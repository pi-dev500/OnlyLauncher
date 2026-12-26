import QtQuick
import QtQuick.Layouts
import Components
import Theme

Rectangle {
    color: Theme.coreOffBlack
    id: page

    signal requestTab(string tab)

    MouseArea {
        anchors.fill: parent
        onClicked: page.forceActiveFocus()
        propagateComposedEvents: false
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 16

        Text {
            text: "Lauch Options"
            font.family: minecraftTenV2.name
            font.pixelSize: 24
            color: Theme.coreWhite
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8

            Text {
                text: "Game Resolution at Launch"
                color: Theme.coreWhite
                Layout.preferredWidth: 220
                Layout.alignment: Qt.AlignVCenter
            }
            Item { Layout.fillWidth: true }
            AppNumberInput {
                id: widthInput
                text: appData.width.toString()
                placeholderText: "width"
                minimum: 1
                maximum: 16384
                Layout.preferredWidth: 100

                onTextChanged: {
                    var v = parseInt(text, 10)
                    if (!isNaN(v) && v !== appData.width)
                        appData.width = v
                }
                Connections {
                    target: appData
                    function onWidthChanged() {
                        var s = appData.width.toString()
                        if (widthInput.text !== s)
                            widthInput.text = s
                    }
                }
            }

            Text {
                text: "X"
                color: Theme.coreWhite
                Layout.alignment: Qt.AlignVCenter
            }

            AppNumberInput {
                id: heightInput
                text: appData.height.toString()
                placeholderText: "height"
                minimum: 1
                maximum: 16384
                Layout.preferredWidth: 100

                onTextChanged: {
                    var v = parseInt(text, 10)
                    if (!isNaN(v) && v !== appData.height)
                        appData.height = v
                }
                Connections {
                    target: appData
                    function onHeightChanged() {
                        var s = appData.height.toString()
                        if (heightInput.text !== s)
                            heightInput.text = s
                    }
                }
            }
        }

        ColumnLayout {
            spacing: 6

            Text {
                text: "Allocated memory"
                color: Theme.coreWhite
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }
            Text {
                text: "(Recommended range: 1024M to 8192M)"
                font.italic: true
                color: Theme.coreGrey2
                wrapMode: Text.WordWrap
                font.pixelSize: 9
            }

            SliderWrap {
                id: memorySlider
                from: appData.minMemory
                to: appData.maxMemory
                value: appData.memory
                stepSize: appData.memoryStep
                Layout.fillWidth: true

                onValueChanged: {
                    if (appData.memory !== value)
                        appData.memory = value
                }
                Connections {
                    target: appData
                    function onMemoryChanged() {
                        if (memorySlider.value !== appData.memory)
                            memorySlider.value = appData.memory
                    }
                }
            }
        }
        
        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            AppCheckbox {
                id: hideOnRunCheck
                checked: appData.hideOnRun !== false
                onToggled: {
                    checked = !checked
                    appData.hideOnRun = checked
                }
            }
            Text {
                Layout.fillWidth: true
                text: "Hide launcher window while game is running"
                color: Theme.coreWhite
            }
        }

        Text {
            text: "Curseforge API"
            font.family: minecraftTenV2.name
            font.pixelSize: 24
            color: Theme.coreWhite
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }

        ColumnLayout {
            Row {
                Text {
                    text: "CurseForge requires an API key to search mods. Get one at "
                    color: Theme.coreGrey1
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                    Layout.fillWidth: true
                }
                AppSmallLink {
                    href: "https://console.curseforge.com/"
                }
            }

            AppInput {
                id: keyInput
                Layout.fillWidth: true
                placeholderText: "$2a$10$..."
                text: appData.curseforgeApiKey

                onEditingFinished: {
                    var v = text.trim()
                    if (v !== appData.curseforgeApiKey)
                        appData.curseforgeApiKey = v
                }

                Connections {
                    target: appData
                    function onCurseforgeApiKeyChanged() {
                        var v = appData.curseforgeApiKey
                        if (keyInput.text !== v)
                            keyInput.text = v
                    }
                }
            }
        }
        Text {
            text: "The Components"
            font.family: minecraftTenV2.name
            font.pixelSize: 24
            color: Theme.coreWhite
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }

        AppButton {
            Layout.alignment: Qt.AlignHCenter
            text: "See The Components"
            onClicked: page.requestTab("components")
        }
        Item { Layout.fillHeight: true }
    }
}