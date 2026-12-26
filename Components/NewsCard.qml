import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Theme

Rectangle {
    id: card

    color: Theme.coreGrey6
    height: 318
    radius: 0
    clip: true

    property string link: ""
    property string imageLink: ""
    property string title: ""
    property string comment: ""
    property string date: ""

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 8

        Image {
            source: card.imageLink
            Layout.fillWidth: true
            Layout.preferredHeight: 150
            fillMode: Image.PreserveAspectCrop
            clip: true
            asynchronous: true
        }

        Text {
            id: titleText
            text: card.title
            font.pixelSize: 18
            font.bold: true
            color: Theme.coreWhite
            wrapMode: Text.Wrap
            elide: Text.ElideRight
            maximumLineCount: 2
            Layout.fillWidth: true
            Layout.maximumHeight: 44
            font.underline: card.hovered
        }

        Text {
            text: card.comment
            font.pixelSize: 14
            color: Theme.coreGrey2
            wrapMode: Text.Wrap
            elide: Text.ElideRight
            maximumLineCount: 3
            Layout.fillWidth: true
            Layout.fillHeight: true
            verticalAlignment: Text.AlignTop
        }

        Text {
            text: card.date
            font.pixelSize: 12
            color: Theme.coreGrey2
            elide: Text.ElideRight
            Layout.fillWidth: true
        }
    }
    
    MouseArea {
        id: mouseArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            if (card.link !== "")
                Qt.openUrlExternally(card.link)
        }
        
        propagateComposedEvents: true
    }

    readonly property bool hovered: mouseArea.containsMouse
}