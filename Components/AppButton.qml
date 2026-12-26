import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Theme

Button {
    id: root

    property string variant: ""
    property color  transparentColor: Theme.coreWhite
    property string iconText: ""
    property url    iconSource: ""
    property string iconPosition: "right"

    leftPadding: 16
    rightPadding: 16
    topPadding: 15
    bottomPadding: 15

    font.pixelSize: 18
    font.weight: Font.ExtraBold
    font.family: "Noto Sans"
    font.letterSpacing: 0.54

    readonly property bool isActive: root.down
    readonly property bool hasIcon: iconSource.toString() !== ""

    readonly property color textColor: {
        switch (root.variant) {
        case "orange":      return root.isActive ? Theme.coreWhite : Theme.coreGrey6
        case "gold":        return Theme.legendsUltraDarkBlue
        case "lightblue":   return Theme.legendsUltraDarkBlue
        case "white":       return Theme.coreGrey5
        case "lightorange": return Theme.legendsUltraDarkBlue
        case "grey":        return Theme.coreGrey6
        case "violet":      return Theme.coreWhite
        case "blue":        return Theme.coreWhite
        case "transparent": return root.isActive||root.hovered ? Theme.coreRichBlack : root.transparentColor
        default:            return Theme.coreWhite
        }
    }

    readonly property color centerBg: {
        switch (root.variant) {
        case "orange":
            return root.isActive ? Theme.dungeonsOrange5
                 : root.hovered  ? Theme.whiteOverlay(Theme.dungeonsOrange4)
                 :                  Theme.dungeonsOrange4
        case "gold":
            return root.isActive ? Theme.marketplaceGold4
                 : root.hovered  ? Theme.whiteOverlay(Theme.marketplaceGold2)
                 :                  Theme.marketplaceGold3
        case "lightblue":
            return root.isActive ? Theme.legendsLightBlue3
                 : root.hovered  ? Theme.whiteOverlay(Theme.legendsLightBlue1)
                 :                  Theme.legendsLightBlue1
        case "white":
            return root.isActive ? Theme.vanillaGrey2
                 : root.hovered  ? Theme.whiteOverlay(Theme.coreOffWhite)
                 :                  Theme.coreOffWhite
        case "lightorange":
            return root.isActive ? Theme.legendsLightOrange3
                 : root.hovered  ? Theme.whiteOverlay(Theme.legendsLightOrange1)
                 :                  Theme.legendsLightOrange1
        case "grey":
            return root.isActive ? Theme.vanillaGrey3
                 : root.hovered  ? Theme.whiteOverlay(Theme.vanillaGrey2)
                 :                  Theme.vanillaGrey2
        case "violet":
            return root.isActive ? Theme.coreViolet4
                 : root.hovered  ? Theme.coreViolet3
                 :                  Theme.coreViolet2
        case "blue":
            return root.isActive ? Theme.vanillaBlue3
                 : root.hovered  ? Theme.vanillaBlue1b
                 :                  Theme.vanillaBlue2
        case "transparent":
            return root.isActive||root.hovered ? root.transparentColor
                 : Qt.rgba(0,0,0,0)
        default:
            return root.isActive ? Theme.vanillaGreen6
                 : root.hovered  ? Theme.blackOverlay(Theme.vanillaGreen5)
                 :                  Theme.vanillaGreen5
        }
    }

    readonly property color topBg: {
        switch (root.variant) {
        case "orange":      return Theme.dungeonsOrange2
        case "gold":        return Theme.marketplaceGold2
        case "lightblue":   return Theme.legendsLightBlue1b
        case "white":       return "#80ffffff"
        case "lightorange": return "#4dffffff"
        case "grey":        return Theme.vanillaGrey1
        case "violet":      return Theme.coreViolet1
        case "blue":        return Theme.vanillaBlue1
        case "transparent": return Qt.rgba(0,0,0,0) 
        default:            return Theme.vanillaGreen4
        }
    }

    readonly property color downBg: {
        switch (root.variant) {
        case "orange":      return Theme.dungeonsOrange5
        case "gold":        return Theme.marketplaceGold4
        case "lightblue":   return Theme.legendsLightBlue6
        case "white":       return Theme.vanillaGrey3
        case "lightorange": return Theme.legendsLightOrange6
        case "grey":        return Theme.vanillaGrey3
        case "violet":      return Theme.coreViolet5
        case "blue":        return Theme.vanillaBlue3
        case "transparent": return Qt.rgba(0,0,0,0) 
        default:            return Theme.vanillaGreen6
        }
    }

    contentItem: RowLayout {
        spacing: 8

        AppIcon {
            Layout.alignment: Qt.AlignVCenter
            Layout.preferredWidth: 20
            Layout.preferredHeight: 20
            visible: root.hasIcon && root.iconPosition === "left"
            source: root.iconSource
            color: root.textColor
        }

        Text {
            id: labelText
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignVCenter
            text: root.text + (root.iconText !== "" ? "  " + root.iconText : "")
            color: root.textColor
            font.pixelSize: root.font.pixelSize
            font.weight: root.font.weight
            font.family: root.font.family
            font.letterSpacing: root.font.letterSpacing
            font.capitalization: Font.AllUppercase
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideRight
        }

        AppIcon {
            Layout.alignment: Qt.AlignVCenter
            Layout.preferredWidth: 20
            Layout.preferredHeight: 20
            visible: root.hasIcon && root.iconPosition === "right"
            source: root.iconSource
            color: root.textColor
        }
    }

    background: Rectangle {
        id: bg
        color: root.centerBg
        border.width: root.variant=="transparent" ? 2 : 0
        border.color:  root.variant=="transparent" ? root.transparentColor : Qt.rgba(0,0,0,0)

        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.top: parent.top
            height: 6
            color: root.topBg
            visible: !root.isActive
        }
        Rectangle {
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            height: 6
            color: root.downBg
            visible: !root.isActive
        }
    }
}