import QtQuick

Item {
    id: root
    clip: true

    default property alias content: contentItem.data

    property bool scrollable: true
    property bool showBar: true
    property real barWidth: 8
    property real barMargin: 4

    property real ease: 0.2
    property real friction: 0.93
    property real wheelStep: 60
    property real padSens: 3.0
    property real dragThresh: 0

    property real pos: 0
    property real goal: 0
    property real vel: 0
    property bool dragActive: false

    readonly property real maxY: Math.max(0, contentItem.implicitHeight - root.height)
    readonly property real barSize: contentItem.implicitHeight > 0
        ? Math.max(0.05, Math.min(1, root.height / contentItem.implicitHeight))
        : 1

    function clamp01(v) { return Math.max(0, Math.min(1, v)) }

    function goTo(p, immediate) {
        goal = clamp01(p)
        if (immediate) { pos = goal; vel = 0 }
    }

    function tick() {
        if (dragActive) return
        goal = clamp01(goal)

        if (Math.abs(vel) > 0.3) {
            var px = pos * maxY + vel
            vel *= friction
            var c = Math.max(0, Math.min(maxY, px))
            if (c !== px) vel = 0
            pos = maxY > 0 ? c / maxY : 0
            goal = pos
        } else {
            vel = 0
            var d = goal - pos
            if (Math.abs(d) * maxY < 0.3) pos = goal
            else pos = clamp01(pos + d * ease)
        }
    }

    onMaxYChanged: {
        pos = clamp01(pos)
        goal = clamp01(goal)
        if (pos >= 1) vel = 0
    }

    MouseArea {
        anchors.fill: parent
        enabled: root.scrollable
        acceptedButtons: Qt.LeftButton
        hoverEnabled: true

        property real pressY: 0
        property real startPos: 0
        property real lastY: 0
        property real lastT: 0
        property bool active: false

        onPressed: (m) => {
            pressY = m.y; startPos = root.pos
            lastY = m.y; lastT = Date.now()
            root.vel = 0
            active = false
        }

        onPositionChanged: (m) => {
            if (!pressed) return
            if (!active) {
                if (Math.abs(m.y - pressY) < root.dragThresh) return
                active = true
                root.dragActive = true
            }
            var now = Date.now()
            var dt = Math.max(1, now - lastT)
            root.vel = (lastY - m.y) / dt * 16
            lastY = m.y; lastT = now

            if (root.maxY > 0)
                root.pos = root.clamp01(startPos + (pressY - m.y) / root.maxY)
            root.goal = root.pos
        }

        onReleased: {
            if (active && Date.now() - lastT > 100) root.vel = 0
            active = false
            root.dragActive = false
        }

        onCanceled: {
            active = false
            root.dragActive = false
            root.vel = 0
        }

        onWheel: (w) => {
            if (!root.scrollable) return
            root.vel = 0
            var dy = 0
            if (w.pixelDelta.y !== 0)
                dy = w.pixelDelta.y * root.padSens
            else if (w.angleDelta.y !== 0)
                dy = (w.angleDelta.y / 120) * root.wheelStep
            if (dy !== 0 && root.maxY > 0)
                root.goal = root.clamp01(root.goal - dy / root.maxY)
            w.accepted = true
        }
    }

    Column {
        id: contentItem
        width: root.width
        y: -root.pos * root.maxY
        spacing: 0
    }

    Timer {
        interval: 16
        repeat: true
        running: root.scrollable
        onTriggered: root.tick()
    }

    AppScrollBar {
        visible: root.showBar && root.scrollable && root.maxY > 0
        anchors.right: parent.right
        anchors.rightMargin: root.barMargin
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: root.barWidth
        position: root.pos
        size: root.barSize
        onMoved: (p) => { root.vel = 0; root.goTo(p, true) }
    }
}