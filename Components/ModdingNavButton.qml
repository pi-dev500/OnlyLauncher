import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Theme

Button {
    id: root

    property string iconName: ""
    property bool active: false

    width: parent.width/3
    height: parent.height

    contentItem: Row {
        spacing: 12
        anchors.verticalCenter: parent.verticalCenter
        width: parent.width
        height: parent.height

        Image {
            width: 24
            height: 24
            source: root.iconName !== "" ? `../assets/icons/${root.iconName}.png` : ""
            sourceSize.width: 24
            sourceSize.height: 24
            smooth: false
        }

        Text {
            text: root.text
            color: Theme.coreWhite
            font.pixelSize: 16
            font.family: "Noto Sans"
            elide: Text.ElideRight
            x: (parent.width-width)/2
        }
    }

    background: Rectangle {
        color: root.hovered ? Qt.rgba(1,1,1,.05) : "transparent"

        Rectangle {
            visible: root.active || root.hovered
            width: 50
            height: 6
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 2
            color: root.hovered ? Theme.coreWhite : Theme.vanillaGreen5
        }
    }
}