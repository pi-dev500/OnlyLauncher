pragma Singleton
import QtQuick

QtObject {
    readonly property color coreWarning2: "#ff605e"
    readonly property color coreWarning1: "#ca3636"

    readonly property color coreWhite:    "#fff"
    readonly property color coreOffWhite: "#f5f5f5"
    readonly property color coreOffBlack: "#171615"
    readonly property color coreRichBlack:"#000"

    readonly property color coreBlack1: "#0e0d0d"
    readonly property color coreGrey1:    "#ede5e2"
    readonly property color coreGrey2:    "#d0c5c0"
    readonly property color coreGrey3:    "#aba09c"
    readonly property color coreGrey4:    "#6b6562"
    readonly property color coreGrey5:    "#4a4a4a"
    readonly property color coreGrey6:    "#1e1e1e"
    readonly property color coreGreen1:   "#a0e081"
    readonly property color coreGreen2:   "#86d562"
    readonly property color coreGreen6:   "#2a641c"
    readonly property color coreViolet1:  "#a163f2"
    readonly property color coreViolet2:  "#7345e5"
    readonly property color coreViolet3:  "#643acb"
    readonly property color coreViolet4:  "#5d2cc6"
    readonly property color coreViolet5:  "#4a1cac"

    readonly property color vanillaGreen1: "#a0e081"
    readonly property color vanillaGreen2: "#86d562"
    readonly property color vanillaGreen4: "#73cc5e"
    readonly property color vanillaGreen5: "#5cb84a"
    readonly property color vanillaGreen6: "#52a535"
    readonly property color vanillaGrey1:  "#e0e0e0"
    readonly property color vanillaGrey2:  "#bdbdbd"
    readonly property color vanillaGrey3:  "#8e8e8e"

    readonly property color vanillaBlue1:  "#7ba4f0"
    readonly property color vanillaBlue1b: "#6489ed"
    readonly property color vanillaBlue2:  "#4a7ee0"
    readonly property color vanillaBlue3:  "#345ab8"

    readonly property color dungeonsOrange2: "#ffb878"
    readonly property color dungeonsOrange4: "#e8813a"
    readonly property color dungeonsOrange5: "#c96520"

    readonly property color marketplaceGold2: "#ffd966"
    readonly property color marketplaceGold3: "#ffc42b"
    readonly property color marketplaceGold4: "#db9f21"

    readonly property color legendsUltraDarkBlue: "#071927"
    readonly property color legendsLightBlue1:    "#a8e7ff"
    readonly property color legendsLightBlue1b:   "#c5f6ff"
    readonly property color legendsLightBlue3:    "#4fc3f7"
    readonly property color legendsLightBlue6:    "#1b7a9e"
    readonly property color legendsLightOrange1:  "#ffd6b0"
    readonly property color legendsLightOrange3:  "#ffa752"
    readonly property color legendsLightOrange6:  "#c67b2e"


    function overlay(base, tint, alpha) {
        return Qt.rgba(
            base.r * (1 - alpha) + tint.r * alpha,
            base.g * (1 - alpha) + tint.g * alpha,
            base.b * (1 - alpha) + tint.b * alpha,
            base.a)
    }
    function blackOverlay(base, alpha) {
        return overlay(base, Qt.rgba(0, 0, 0, 1), alpha === undefined ? 0.1 : alpha)
    }
    function whiteOverlay(base, alpha) {
        return overlay(base, Qt.rgba(1, 1, 1, 1), alpha === undefined ? 0.2 : alpha)
    }
}