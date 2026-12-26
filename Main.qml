import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Components
import Theme

ApplicationWindow {
    id: rootWindow
    visible: true
    width: 900
    height: 800
    title: "OnlyLauncher"

    Connections {
        target: game
        function onGameStarted() {
            if (appData.hideOnRun)
                rootWindow.visible = false
        }
        function onGameStopped() {
            rootWindow.visible = true
        }
        function onCrashReport(report) {
            crashDialog.reportText = report
            crashDialog.open()
        }
    }

    FontLoader {
        id: minecraftTenV2
        source: "assets/fonts/Minecraft-Ten-v2.ttf"
    }
    FontLoader {
        id: minecraftSevenV2
        source: "assets/fonts/Minecraft-Seven-v2.ttf"
    }
    Shortcut {
        sequence: "F5"
        context: Qt.ApplicationShortcut
        onActivated: {
            if (official_news && official_news.forceRefresh)
                official_news.forceRefresh();
        }
    }

    Rectangle {
        anchors.fill: parent
        color: Theme.coreOffBlack
        id: page

        MouseArea {
            anchors.fill: parent
            onClicked: page.forceActiveFocus()
            propagateComposedEvents: false
        }

        RowLayout {
            anchors.fill: parent
            spacing: 0

            Rectangle {
                id: sidebar
                color: Theme.coreGrey6
                Layout.preferredWidth: 220
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8

					NavButton {
						text: "News"
						iconName: "newspaper"
						Layout.fillWidth: true
						active: content.source == "News.qml"
						onClicked: content.source = "News.qml"
					}
					NavButton {
						text: "Profiles"
						iconName: "profiles"
						Layout.fillWidth: true
						active: content.source == "Profile.qml"
						onClicked: content.source = "Profile.qml"
					}
					NavButton {
						text: "Versions"
						iconName: "versions"
						Layout.fillWidth: true
						active: content.source == "Versions.qml"
						onClicked: content.source = "Versions.qml"
					}
					NavButton {
						text: "Modding"
						iconName: "mod"
						Layout.fillWidth: true
						active: content.source == "Modding.qml"
						onClicked: content.source = "Modding.qml"
					}
					NavButton {
						text: "Options"
						iconName: "options"
						Layout.fillWidth: true
						active: content.source == "Options.qml"
						onClicked: content.source = "Options.qml"
					}
                    Item {
                        Layout.fillHeight: true
                    }
                    Text{
                        text: appData.profileNames[appData.activeProfile]
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        color: Theme.coreGrey2
                        wrapMode: Text.WordWrap
                    }
                    Text{
                        text: {
                            var vs = appData.versions
                            if (appData.activeVersion >= 0 && appData.activeVersion < vs.length)
                                return vs[appData.activeVersion].name || ""
                            return appData.currentVersion || ""
                        }
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        color: Theme.coreGrey2
                        wrapMode: Text.WordWrap
                    }
                    Text{
                        text: {
                            var vs = appData.versions
                            if (appData.activeVersion >= 0 && appData.activeVersion < vs.length)
                                return vs[appData.activeVersion].modloader || "vanilla"
                            return "vanilla"
                        }
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        color: Theme.coreGrey2
                        wrapMode: Text.WordWrap
                    }
                    Text{
                        text: {
                            var vs = appData.versions
                            if (appData.activeVersion >= 0 && appData.activeVersion < vs.length) {
                                var v = vs[appData.activeVersion]
                                var s = v.version || ""
                                if (v.modloader && v.modloader !== "vanilla")
                                    s += " - " + v.modloader
                                if (v.loaderVersion)
                                    s += " " + v.loaderVersion
                                return s
                            }
                            return appData.currentVersion || ""
                        }
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        color: Theme.coreGrey2
                        wrapMode: Text.WordWrap
                    }

                    AppButton {
                        id: playButton
                        text: game.running ? "Running…"
                            : game.starting ? "Starting…"
                            : "Play"
                        Layout.fillWidth: true
                        Layout.margins: 8
                        enabled: game.canStart
                        onClicked: game.start()
                    }
                    Rectangle {
                        visible: game.starting
                        width: playButton.width
                        height: 4
                        color: Theme.coreGrey5

                        Rectangle {
                            width: parent.width * game.progressFraction
                            height: parent.height
                            color: Theme.vanillaGreen2

                            Behavior on width {
                                NumberAnimation { duration: 120 }
                            }
                        }
                    }
                    Text {
                        visible: game.starting && game.progress !== ""
                        text: game.progress
                        color: Theme.coreGrey2
                        font.pixelSize: 11
                        horizontalAlignment: Text.AlignHCenter
                        width: playButton.width
                    }
                    Text {
                        visible: game.error !== ""
                        text: game.error
                        color: Theme.coreWarning2
                    }
                }
            }

            Loader {
                id: content
                objectName: "contentLoader"
                Layout.fillWidth: true
                Layout.fillHeight: true
                source: "News.qml"

                onLoaded: {
                    if (item && item.requestTab)
                        item.requestTab.connect(handleRequestTab)
                }

                function handleRequestTab(tab) {
                    if (tab === "options")
                        content.source = "Options.qml"
                    else if (tab === "components")
                        content.source = "Components.qml"
                }
            }
        }
    }

    Dialog {
        id: crashDialog
        modal: true
        anchors.centerIn: parent
        width: Math.min(rootWindow.width - 80, 900)
        height: Math.min(rootWindow.height - 80, 650)
        closePolicy: Popup.CloseOnEscape
        property string reportText: ""

        contentItem: ColumnLayout {
            spacing: 12

            Text {
                text: "Minecraft s'est arrêté de façon inattendue."
                font.family: minecraftTenV2.name
                font.pixelSize: 24
                color: Theme.coreGreen1
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true

                TextArea {
                    id: crashArea
                    text: crashDialog.reportText
                    readOnly: true
                    selectByMouse: true
                    wrapMode: TextEdit.NoWrap
                    font.family: "monospace"
                    font.pixelSize: 11
                    color: Theme.coreGrey1
                    background: Rectangle {
                        color: Theme.coreBlack1
                    }
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true

                AppButton {
                    text: "Copier le rapport"
                    onClicked: {
                        crashArea.selectAll()
                        crashArea.copy()
                        crashArea.deselect()
                    }
                }

                Item { Layout.fillWidth: true }

                AppButton {
                    text: "Fermer"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: crashDialog.close()
                }
            }
        }
    }
}