import QtQuick
import QtQuick.Layouts
import Theme
import Components

Flow {
    id: root

    property var options: []
    property var selectedKeys: []

    signal selectionChanged(var keys)

    spacing: 6

    function isSelected(key) {
        return selectedKeys.indexOf(key) !== -1
    }

    function toggleKey(key) {
        var next = selectedKeys.slice()
        var i = next.indexOf(key)
        if (i === -1) next.push(key)
        else next.splice(i, 1)
        selectionChanged(next)
    }

    Repeater {
        model: root.options

        delegate: Rectangle {
            required property var modelData
            required property int index

            readonly property bool selected: root.isSelected(modelData.key)

            width: row.implicitWidth + 16
            height: 40
            border.color: selected ? Theme.coreGreen1 : Theme.coreWhite
            border.width: 1
            color: "transparent"

            RowLayout {
                id: row
                anchors.centerIn: parent
                spacing: 6

                Text {
                    text: modelData.label
                    color: Theme.coreWhite
                    font.pixelSize: 13
                }

                AppIcon {
                    visible: selected
                    size: 10
                    source: "../assets/icons/close-big.svg"
                    color: rectarea.containsMouse ? Theme.coreGreen1 : Theme.coreWhite
                }
            }

            MouseArea {
                id: rectarea
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.toggleKey(modelData.key)
            }
        }
    }
}