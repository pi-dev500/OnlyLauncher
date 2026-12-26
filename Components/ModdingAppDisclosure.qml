import QtQuick
import QtQuick.Layouts
import Theme
import Components

Item {
    id: root

    property string title: ""
    property bool expanded: false
    property bool showChevron: true
    property bool isClearable: false
    property int count: 0

    default property alias content: contentColumn.data

    signal toggled(bool expanded)
    signal clearRequested()

    implicitWidth: 300
    implicitHeight: header.height + (expanded ? contentArea.implicitHeight : 0)

    Item {
        id: header
        width: parent.width
        height: 58

        Rectangle {
            width: parent.width
            height: 1
            color: Theme.coreRichBlack
        }
        Rectangle {
            y: 1
            width: parent.width
            height: 1
            color: Theme.coreGrey5
        }

        Row {
            x: 0
            y: (parent.height - height) / 2
            spacing: 8

            Text {
                text: root.title
                color: Theme.coreGrey2
                font.pixelSize: 16
                elide: Text.ElideRight
            }
            Text {
                visible: root.count != 0
                text: "(" + root.count.toString() + ")"
                color: Theme.coreGrey3
                font.pixelSize: 16
                font.family: minecraftSevenV2.name
                font.bold: true
            }
        }

        Row {
            x: parent.width - width
            y: (parent.height - height) / 2
            spacing: 8

            Text {
                visible: root.isClearable
                text: "CLEAR"
                font.pixelSize: 12
                color: Theme.vanillaGreen1

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: {
                        mouse.accepted = true
                        root.clearRequested()
                    }
                }
            }

            AppIcon {
                visible: root.showChevron
                source: "../assets/icons/chevron-right.svg"
                size: 14
                smooth: true
                rotation: root.expanded ? 90 : 0
                Behavior on rotation {
                    NumberAnimation { duration: 120; easing.type: Easing.InOutQuad }
                }
                color: Theme.coreWhite
            }
        }

        MouseArea {
            id: mouseHeader
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            z: -1
            onClicked: {
                root.expanded = !root.expanded
                root.toggled(root.expanded)
            }
        }
    }

    Item {
        id: contentArea
        width: parent.width
        y: header.height
        visible: root.expanded
        implicitHeight: contentColumn.implicitHeight + 24

        ColumnLayout {
            id: contentColumn
            anchors.top: parent.top
            anchors.topMargin: 13
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: 12
            anchors.rightMargin: 12
            spacing: 8
        }
    }
}