import QtQuick
import QtQuick.Controls
import Theme

Slider {
    id: root

    property real trackHeight: 12
    property real handleWidth: 28
    property real handleHeight: 30
    property real bandHeight: 4

    padding: 0
    implicitHeight: handleHeight

    background: Rectangle {
        x: root.leftPadding
        y: root.topPadding + (root.availableHeight - height) / 2
        width: root.availableWidth
        height: root.trackHeight
        color: Theme.vanillaGrey3
        border.color: Theme.coreOffBlack

        Rectangle {
            width: root.visualPosition * parent.width
            height: parent.height
            color: Theme.vanillaGreen5
        }
                
        Rectangle {
            anchors.left: parent.left
            anchors.top: parent.top
            width: parent.width
            height: 4
            color: Qt.rgba(1, 1, 1, 0.2)
        }
        Rectangle {
            anchors.left: parent.left
            anchors.top: parent.top
            width: 4
            height: parent.height
            color: Qt.rgba(1, 1, 1, 0.2)
        }

        Rectangle {
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            width: parent.width
            height: 4
            color: Qt.rgba(1, 1, 1, 0.1)
        }
        Rectangle {
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            width: 4
            height: parent.height
            color: Qt.rgba(1, 1, 1, 0.1)
        }
    }

    handle: Rectangle {
        x: root.leftPadding + root.visualPosition * (root.availableWidth - width)
        y: root.topPadding + (root.availableHeight - height) / 2
        width: root.handleWidth
        height: root.handleHeight
        border.width: 2
        border.color: Theme.coreOffBlack


        color: Theme.coreGrey5

        Rectangle {
            y:2
            x:2
            width: parent.width-4
            height: parent.height-6-4
            border.color: Theme.vanillaGrey2
            border.width: 3
            color: Theme.vanillaGrey3
        }
    }

}