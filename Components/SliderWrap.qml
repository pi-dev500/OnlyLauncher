import QtQuick
import QtQuick.Layouts
import Components
import Theme

RowLayout {
    id: root

    implicitWidth: 320
    implicitHeight: 70
    width: parent.width-12
    height: parent.height-12-6
    y:6
    x:6
    spacing: 12

    property real from: 0
    property real to: 100
    property real stepSize: 1
    property real value: 50

    AppSlider {
        id: memorySlider
        from: root.from
        to: root.to
        value: root.value
        stepSize: root.stepSize
        Layout.fillWidth: true
    }

    AppNumberInput {
        id: memoryInput
        text: String(Math.round(root.value))
        placeholderText: "MB"
        minimum: root.from
        maximum: root.to
        step: root.stepSize
        Layout.preferredWidth: 100
    }

    Connections {
        target: memorySlider
        function onValueChanged() {
            root.value = memorySlider.value
            if (!memoryInput.activeFocus)
                memoryInput.text = String(Math.round(memorySlider.value))
        }
    }

    Connections {
        target: memoryInput
        function onEditingFinished() {
            let n = memoryInput.number
            const step = memorySlider.stepSize
            if (step > 0)
                n = memorySlider.from + Math.round((n - memorySlider.from) / step) * step
            n = Math.max(memorySlider.from, Math.min(memorySlider.to, n))
            memorySlider.value = n
            root.value = n
            memoryInput.text = String(n)
        }
    }
}