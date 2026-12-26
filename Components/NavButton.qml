import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Theme

Button {
    id: root

    property string iconName: ""
    property bool active: false

    padding: 12
    horizontalPadding: 16
    verticalPadding: 10
    width: parent.width

    contentItem: Row {
        spacing: 12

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
        }
    }

    background: Rectangle {
        color: root.hovered ? Qt.rgba(1,1,1,.05) : "transparent"

        Rectangle {
            visible: root.active || root.hovered
            width: 6
            height: 15
            anchors.left: parent.left
            anchors.leftMargin: 2
            anchors.verticalCenter: parent.verticalCenter
            color: root.hovered ? Theme.coreWhite : Theme.vanillaGreen5 
        }
    }
}