import QtQuick
import QtQuick.Controls
import Theme
import Components

AppInput{
    id: root
    property real minimum: 0
    property real maximum: Number.POSITIVE_INFINITY
    property real step: 1
    property int  decimals: 0

    readonly property real number: {
        var n = parseFloat(root.text)
        if (isNaN(n)) n = root.minimum
        return Math.max(root.minimum, Math.min(root.maximum, n))
    }

    inputMethodHints: Qt.ImhFormattedNumbersOnly
    validator: DoubleValidator {
        bottom: root.minimum
        top: isFinite(root.maximum) ? root.maximum : 1e308
        decimals: root.decimals
        notation: DoubleValidator.StandardNotation
        locale: "C"
    }

    onEditingFinished: {
        var n = parseFloat(text)
        if (isNaN(n)) n = root.minimum
        n = Math.max(root.minimum, Math.min(root.maximum, n))
        var formatted = (root.decimals === 0 ? String(Math.round(n)) : n.toFixed(root.decimals))
        if (text !== formatted)
            text = formatted
    }

}