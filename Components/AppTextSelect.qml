import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Theme

Item {
    id: root

    property var model: []
    property string text: ""
    property string placeholderText: "search"
    property bool valid: true
    property bool showSuggestions: false

    // Alias vers le focus réel du TextInput (activeFocus est FINAL sur Item,
    // on ne peut pas le redéclarer → on expose hasFocus).
    readonly property bool hasFocus: input.activeFocus

    readonly property var filteredModel: {
        var q = (text || "").toLowerCase().trim()
        if (!q)
            return model
        return model.filter(function(v) {
            return String(v).toLowerCase().indexOf(q) !== -1
        })
    }

    signal editingFinished()
    signal accepted()
    signal textEdited()

    function _selectSuggestion(value) {
        showSuggestions = false
        text = value
        valid = (text === "" || model.indexOf(text) !== -1)
        input.focus = false
        editingFinished()
    }

    function forceInputFocus() {
        input.forceActiveFocus()
    }

    implicitWidth: 200
    implicitHeight: 41

    onTextChanged: {
        valid = (text === "" || model.indexOf(text) !== -1)
    }

    onHasFocusChanged: {
        showSuggestions = hasFocus
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 12
        anchors.rightMargin: 12
        spacing: 12

        TextInput {
            id: input
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignVCenter
            text: root.text
            color: Theme.coreGreen2
            font.pixelSize: 14
            font.capitalization: Font.AllUppercase
            selectByMouse: true
            clip: true

            onTextChanged: {
                if (root.text !== text) {
                    root.text = text
                    root.textEdited()
                }
            }

            onActiveFocusChanged: {
                root.showSuggestions = activeFocus
            }

            onAccepted: {
                root.accepted()
                input.focus = false
            }

            Keys.onEscapePressed: function(event) {
                input.focus = false
                event.accepted = true
            }
        }

        Text {
            visible: root.text === "" && !root.hasFocus
            text: root.placeholderText
            color: Theme.coreGreen2
            font.pixelSize: 14
            font.capitalization: Font.AllUppercase
            Layout.fillWidth: true
            verticalAlignment: Text.AlignVCenter
        }
    }

    MouseArea {
        id: buttonArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            input.forceActiveFocus()
        }
    }

    Popup {
        id: suggestPopup
        padding: 0
        margins: 0
        parent: root
        y: root.height
        width: root.width
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        visible: root.hasFocus
                 && root.showSuggestions
                 && root.filteredModel.length > 0
        onClosed: root.showSuggestions = false

        background: Rectangle {
            color: Theme.coreOffBlack

            Rectangle {
                anchors.left: parent.left
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                width: 1
                color: Theme.coreGreen2
            }
            Rectangle {
                anchors.right: parent.right
                anchors.top: parent.top
                anchors.bottom: parent.bottom
                width: 1
                color: Theme.coreGreen2
            }
            Rectangle {
                anchors.bottom: parent.bottom
                anchors.left: parent.left
                anchors.right: parent.right
                height: 1
                color: Theme.coreGreen2
            }
        }

        contentItem: ListView {
            id: selectList
            implicitHeight: Math.min(contentHeight, 260)
            clip: true
            model: root.filteredModel

            delegate: Rectangle {
                required property string modelData
                required property int index

                readonly property bool isCurrent: modelData === root.text

                x: 1
                width: ListView.view.width - 2
                height: 52
                color: hovered || isCurrent ? Theme.coreGrey6 : "transparent"
                border.width: isCurrent ? 1 : 0
                border.color: Theme.coreWhite

                property bool hovered: false

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 16
                    anchors.topMargin: 14
                    anchors.bottomMargin: 14
                    spacing: 12

                    Text {
                        text: modelData
                        color: Theme.coreWhite
                        font.pixelSize: 14
                        Layout.fillWidth: true
                        verticalAlignment: Text.AlignVCenter
                        font.capitalization: Font.AllUppercase
                    }

                    AppIcon {
                        visible: isCurrent
                        source: visible ? "../assets/icons/checked.svg" : ""
                        size: 16
                        smooth: true
                        color: Theme.coreGreen2
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onEntered: parent.hovered = true
                    onExited: parent.hovered = false
                    onClicked: root._selectSuggestion(modelData)
                }
            }
        }
    }

    Rectangle {
        visible: root.hasFocus
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        height: 1
        color: Theme.coreGreen2
        z: 999
    }
    Rectangle {
        visible: root.hasFocus
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: 1
        color: Theme.coreGreen2
        z: 999
    }
    Rectangle {
        visible: root.hasFocus
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: 1
        color: Theme.coreGreen2
        z: 999
    }
    Rectangle {
        visible: root.hasFocus
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        anchors.right: parent.right
        height: 1
        color: Theme.coreGreen2
        z: 999
    }
}