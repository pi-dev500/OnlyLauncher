import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import Components
import Theme

Rectangle {
    id: root

    property var mod: ({})
    property var canInstall: true
    signal installRequested(var mod)

    implicitHeight: 120
    color: Theme.coreGrey6

    RowLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 12

        Image {
            Layout.preferredWidth: 64
            Layout.preferredHeight: 64
            source: root.mod.iconUrl || ""
            fillMode: Image.PreserveAspectFit
            asynchronous: true
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 2

            Text {
                text: root.mod.name || ""
                color: Theme.coreWhite
                font.pixelSize: 16
                font.bold: true
                Layout.fillWidth: true
                elide: Text.ElideRight
            }

            Text {
                text: root.mod.author || "?"
                color: Theme.coreGrey2
                font.pixelSize: 12
                Layout.fillWidth: true
                elide: Text.ElideRight
            }

            Text {
                text: root.mod.description || ""
                color: Theme.coreGrey1
                font.pixelSize: 12
                Layout.fillWidth: true
                elide: Text.ElideRight
                maximumLineCount: 2
            }
        }

        ColumnLayout {
            spacing: 4

            Row{
                Layout.alignment: Qt.AlignHCenter
                spacing: 6
                Text {
                    text: {
                        var d = root.mod.downloads || 0
                        if (d >= 1000000) return (d / 1000000).toFixed(1) + "M"
                        if (d >= 1000)    return (d / 1000).toFixed(1) + "K"
                        return String(d)
                    }
                    color: Theme.coreGrey2
                    font.pixelSize: 12
                }
                AppIcon{
                    source: "../assets/icons/download.svg"
                    size: 12
                    color: Theme.coreGrey2
                    y: (parent.height - height)/2
                }
            }

            Rectangle {
                Layout.preferredWidth: 90
                Layout.preferredHeight: 32
                color: Theme.marketplaceGold3
                border.width: 1
                visible: root.canInstall
                Row{
                    spacing: 8
                    anchors.centerIn: parent
                    Text {
                        text: "Install"
                        color: Theme.coreGrey6
                        font.pixelSize: 12
                        font.bold: true
                    }

                    AppIcon{
                        source: "../assets/icons/download.svg"
                        size: 12
                        color: Theme.coreGrey6
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: page.installMod(modelData)
                }
            }
        }
    }
}