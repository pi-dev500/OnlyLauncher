import QtQuick
import QtQuick.Controls
import Theme

Text {
    id: root
    
    property url href: ""
    signal clicked()

    text: href
    color: Theme.coreGreen1
    font.underline: rootArea.containsMouse
    font.pixelSize: 12

    MouseArea {
        id: rootArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: root.href !== "" ? Qt.PointingHandCursor : Qt.ArrowCursor

        onClicked: {
            root.clicked()
            if (root.href !== "")
                Qt.openUrlExternally(root.href)
        }
    }
}