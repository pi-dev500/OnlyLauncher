import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import Theme

Item {
    id: root
    clip: true

    anchors.fill: parent

    property bool opened: false
    property int panelWidth: 372
    property int results: 0
    property int animationDuration: 180
    property bool closeOnOverlayClick: true
    property bool closeOnEscape: true
    property int contentPadding: 12
    property var reset: null

    default property alias content: contentColumn.data

    signal closeRequested()

    function open()  { if (!opened) opened = true }
    function close() { if (opened) { opened = false; closeRequested() } }
    function toggle() { if (opened) close(); else open() }

    Rectangle {
        x: root.opened ? root.width - width - 4 : root.width
        width: 4
        height: root.height
        anchors.top: parent.top
        z: 10
        color: Qt.rgba(0, 0, 0, 0.64)

        Behavior on x {
            NumberAnimation { duration: root.animationDuration
                              easing.type: Easing.InOutQuad }
        }
    }

    Rectangle {
        id: overlay
        anchors.fill: parent
        color: "transparent"
        visible: root.opened
        z: 10

        MouseArea {
            anchors.fill: parent
            enabled: root.closeOnOverlayClick
            onClicked: root.close()
        }
    }

    Rectangle {
        id: panel
        z: 11
        width: Math.min(root.panelWidth, root.width)
        height: root.height
        anchors.top: parent.top
        color: Theme.coreOffBlack
        visible: true
        x: root.opened ? root.width - width : root.width + 4

        Behavior on x {
            NumberAnimation { duration: root.animationDuration
                              easing.type: Easing.InOutQuad }
        }

        MouseArea {
            anchors.fill: parent
        }

        Text {
            text: root.results.toString() + " Results"
            color: Theme.coreGrey3
            font.pixelSize: 20
            font.weight: 400
            font.family: minecraftSevenV2.name
            elide: Text.ElideRight
            x: 24
            y: 24
        }

        AppIcon {
            x: parent.width - 48
            y: 24
            source: "../assets/icons/close-big.svg"
            size: 24
            smooth: true
            color: Theme.coreWhite

            MouseArea {
                id: mouseClose
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                onClicked: root.close()
            }
        }

        ColumnLayout {
            x: 24
            y: 68
            width: parent.width - 24
            height: parent.height - 106
            spacing: 0

            Flickable {
                id: flick
                Layout.fillWidth: true
                Layout.fillHeight: true
                contentWidth: width
                contentHeight: contentColumn.implicitHeight + root.contentPadding * 2
                clip: true
                boundsBehavior: Flickable.StopAtBounds

                ColumnLayout {
                    id: contentColumn
                    width: flick.width - root.contentPadding * 2
                    x: root.contentPadding
                    y: root.contentPadding
                    spacing: 12
                }
            }
        }

        Rectangle {
            y: parent.height - 82
            width: parent.width
            height: 82
            color: Theme.coreGrey6

            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 24
                anchors.rightMargin: 24
                spacing: 12

                AppButton {
                    text: "APPLY"
                    variant: "transparent"
                    onClicked: root.close()
                }

                Item { Layout.fillWidth: true }

                AppButton {
                    text: "CLEAR ALL"
                    onClicked: {
                        if (root.reset !== null)
                            root.reset()
                    }
                }
            }
        }
    }

    Keys.onEscapePressed: function(event) {
        if (root.closeOnEscape && root.opened) {
            root.close()
            event.accepted = true
        }
    }

    onOpenedChanged: {
        if (opened)
            forceActiveFocus()
    }
}