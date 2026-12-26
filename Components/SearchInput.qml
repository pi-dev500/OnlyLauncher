import QtQuick
import QtQuick.Controls
import Theme

TextField {
    id: root

    placeholderText : "search"

    implicitHeight: 68
    implicitWidth: 656
    height: 68
    width: 656

    leftPadding: 24 + searchIcon.size + 16
    rightPadding: 24
    topPadding: 8
    bottomPadding: 8

    color: Theme.coreWhite
    placeholderTextColor: Theme.coreGrey3
    font.pixelSize: 16
    font.family: minecraftSevenV2.name
    selectByMouse: true

    AppIcon {
        id: searchIcon
        source: "../assets/icons/search.svg"
        size: 24
        anchors.left: parent.left
        anchors.leftMargin: 12
        anchors.verticalCenter: parent.verticalCenter
    }

    background: Rectangle {
        color: Theme.coreBlack1
        border.color: root.activeFocus ? Theme.vanillaGreen2 : Theme.coreGrey4
        border.width: 1
    }

    Keys.onEscapePressed: function(event) {
        root.focus = false
        event.accepted = true
    }
}