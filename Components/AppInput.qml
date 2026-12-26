import QtQuick
import QtQuick.Controls
import Theme

TextField {
    id: root

    property bool valid: true
    
    implicitHeight: 48
    implicitWidth: 200

    leftPadding: 12
    rightPadding: 12
    topPadding: 10
    bottomPadding: 10

    color: Theme.coreWhite
    placeholderTextColor: Qt.rgba(1, 1, 1, 0.4)
    font.pixelSize: 16
    font.family: "Noto Sans"
    selectByMouse: true

    background: Rectangle {
        color: Theme.coreGrey6
        border.color: root.valid ? Theme.vanillaGrey3 : Theme.coreWarning2
        border.width: 2

        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            anchors.leftMargin: 2
            anchors.rightMargin: 2
            anchors.topMargin: 2
            height: 6
            color: Qt.rgba(0,0,0,.5)
            radius: 0
        }
    }
    Keys.onEscapePressed: (event) => {
        focus = false
        event.accepted = true
    }
}