import QtQuick

Item {
    id: root

    property real position: 0
    property real size: 0.3
    property real minThumb: 30
    property bool interactive: true

    property color trackColor: Qt.rgba(1, 1, 1, 0.05)
    property color thumbColor: Qt.rgba(1, 1, 1, 0.30)
    property color thumbHover: Qt.rgba(1, 1, 1, 0.55)

    signal moved(real newPos)

    implicitWidth: 8

    Rectangle {
        id: track
        anchors.fill: parent
        color: root.trackColor

        MouseArea {
            anchors.fill: parent
            enabled: root.interactive
            acceptedButtons: Qt.LeftButton
            onClicked: (m) => {
                var p = m.y / track.height
                root.moved(Math.max(0, Math.min(1, p)))
            }
        }
    }

    Rectangle {
        id: thumb

        readonly property real thumbH: Math.max(root.minThumb, track.height * root.size)
        readonly property real travel: Math.max(0, track.height - thumbH)

        width: parent.width + (thumbArea.containsMouse || thumbArea.pressed ? 4 : 0)
        x: thumbArea.containsMouse || thumbArea.pressed ? -2 : 0
        height: thumbH
        y: root.position * travel
        color: thumbArea.containsMouse || thumbArea.pressed
               ? root.thumbHover
               : root.thumbColor

        MouseArea {
            id: thumbArea
            anchors.fill: parent
            enabled: root.interactive
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor

            property real pressSceneY: 0
            property real startPos: 0

            onPressed: (m) => {
                pressSceneY = thumbArea.mapToItem(null, m.x, m.y).y
                startPos = root.position
            }
            onPositionChanged: (m) => {
                if (!pressed || thumb.travel <= 0) return
                var cur = thumbArea.mapToItem(null, m.x, m.y).y
                var p = startPos + (cur - pressSceneY) / thumb.travel
                root.moved(Math.max(0, Math.min(1, p)))
            }
        }
    }
}