import QtQuick
import QtQuick.Layouts
import Theme

Item {
    id: root

    property string title: ""
    property bool expanded: false
    property bool showChevron: true
    property int contentPadding: 12
    property color headerColor: Theme.coreGrey6
    property color headerColorHover: Theme.coreGrey5
    property color headerColorExpanded: Theme.coreGrey6

    default property alias content: contentColumn.data

    signal toggled(bool expanded)

    implicitWidth: 300
    implicitHeight: header.height
                    + (expanded ? contentColumn.implicitHeight
                                  + contentPadding * 2 + 1 : 0)

    Item {
        id: header
        width: parent.width
        height: 58

        Rectangle{
            x:0
            y:0
            width: parent.width
            height: 1
            color: Theme.coreRichBlack
        }

        Rectangle{
            x:0
            y:1
            width: parent.width
            height: 1
            color: Theme.coreGrey5
        }

        Text {
            x: 0
            y: (parent.height-height)/2
            text: root.title
            color: Theme.coreGrey2
            font.pixelSize: 16
            font.bold: true
            elide: Text.ElideRight
        }

        AppIcon {
            x: parent.width-width
            y: (parent.height-height)/2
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

        MouseArea {
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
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
        implicitHeight: contentColumn.implicitHeight + root.contentPadding * 2

        ColumnLayout {
            id: contentColumn
            anchors.top: parent.top
            anchors.topMargin: 1 + root.contentPadding
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: root.contentPadding
            anchors.rightMargin: root.contentPadding
            spacing: 8
        }
    }

}