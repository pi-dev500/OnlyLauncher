import QtQuick
import QtQuick.Controls
import Theme

Item {
    id: root
    width: 24
    height: 24

    property bool checked: false

    signal toggled()

    Rectangle {
        id: bg
        anchors.fill: parent
        color: root.checked ? Theme.vanillaGreen4 : Theme.vanillaGreen2

        Rectangle {
            anchors.left: parent.left; anchors.top: parent.top
            width: parent.width; height: 4
            color: Qt.rgba(1, 1, 1, 0.2)
        }
        Rectangle {
            anchors.left: parent.left; anchors.top: parent.top
            width: 4; height: parent.height
            color: Qt.rgba(1, 1, 1, 0.2)
        }
        Rectangle {
            anchors.right: parent.right; anchors.bottom: parent.bottom
            width: parent.width; height: 4
            color: Qt.rgba(1, 1, 1, 0.1)
        }
        Rectangle {
            anchors.right: parent.right; anchors.bottom: parent.bottom
            width: 4; height: parent.height
            color: Qt.rgba(1, 1, 1, 0.1)
        }
    }

    Image {
        anchors.centerIn: parent
        width: 16; height: 12
        source: "../assets/icons/checked.svg"
        sourceSize.width: 16; sourceSize.height: 12
        smooth: false
        visible: root.checked
    }

    MouseArea {
        anchors.fill: parent
        cursorShape: Qt.PointingHandCursor
        onClicked: root.toggled()
    }
}