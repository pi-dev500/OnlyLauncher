import QtQuick
import QtQuick.Layouts
import Theme

Rectangle {
    id: card

    color: Theme.coreGrey6
    height: 218
    clip: true

    property string title: ""
    property string code: ""

    default property alias content: preview.data

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 8

        Item {
            Layout.fillWidth: true
            Layout.preferredHeight: 150
            Column {
                id: preview
                anchors.centerIn: parent
            }
        }

        Text {
            text: card.title
            font.pixelSize: 18
            font.bold: true
            color: Theme.coreWhite
            Layout.fillWidth: true
        }

        Text {
            text: card.code
            font.pixelSize: 14
            color: Theme.coreGrey2
            font.family: "monospace"
            wrapMode: Text.Wrap
            Layout.fillWidth: true
            Layout.fillHeight: true
            verticalAlignment: Text.AlignTop
        }
    }
}
