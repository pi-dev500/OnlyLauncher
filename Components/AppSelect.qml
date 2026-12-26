import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Components
import Theme

Rectangle {
    id: root

    property var model: []
    property int currentIndex: 0
    property real _lastCloseTime: 0

    function entryAt(i) {
        if (i < 0 || i >= model.length)
            return null
        var e = model[i]
        if (typeof e === "string")
            return { name: e, icon: "" }
        if (e && typeof e === "object")
            return { name: e.name || "", icon: e.icon || "" }
        return { name: String(e), icon: "" }
    }

    readonly property var currentValue: entryAt(currentIndex)
    readonly property bool hasIcon:
        currentValue !== null && currentValue.icon !== ""

    signal changed(var value)

    implicitWidth: 200
    implicitHeight: 41
    color: buttonArea.containsMouse
           ? Theme.coreGrey6
           : (selectPopup.opened ? Theme.coreOffBlack : "transparent")

    Rectangle {
        visible: selectPopup.opened
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        height: 1
        color: Theme.coreGreen2
    }
    Rectangle {
        visible: selectPopup.opened
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: 1
        color: Theme.coreGreen2
    }
    Rectangle {
        visible: selectPopup.opened
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        width: 1
        color: Theme.coreGreen2
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 12
        anchors.rightMargin: 12
        spacing: 12

        AppIcon {
            visible: root.hasIcon
            source: root.hasIcon
                    ? "../assets/icons/loaders/" + root.currentValue.icon + ".svg"
                    : ""
            size: 24
            color: Theme.coreGreen2
        }

        Text {
            text: root.currentValue ? root.currentValue.name : ""
            color: Theme.coreGreen2
            font.pixelSize: 14
            Layout.fillWidth: true
            verticalAlignment: Text.AlignVCenter
            font.capitalization: Font.AllUppercase
        }

        AppIcon {
            size: 14
            source: "../assets/icons/chevron-down.svg"
            smooth: true
            color: Theme.coreOffWhite
            rotation: selectPopup.opened ? 180 : 0
            Behavior on rotation {
                NumberAnimation { duration: 100 }
            }
        }
    }

    MouseArea {
        id: buttonArea
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: {
            if (selectPopup.opened) {
                selectPopup.close()
            } else if (Date.now() - root._lastCloseTime > 300) {
                selectPopup.open()
            }
        }
    }

    Popup {
        id: selectPopup
        padding: 0
        margins: 0
        parent: root
        y: root.height
        width: root.width
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
        onClosed: root._lastCloseTime = Date.now()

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
            model: root.model

            delegate: Rectangle {
                required property var modelData
                required property int index

                readonly property var entry:
                    typeof modelData === "string"
                    ? { name: modelData, icon: "" }
                    : (modelData && typeof modelData === "object")
                      ? { name: modelData.name || "",
                          icon: modelData.icon || "" }
                      : { name: String(modelData), icon: "" }

                x: index === root.currentIndex?0:1
                width: ListView.view.width - (index === root.currentIndex?0:2)
                height: 52
                color: hovered || index === root.currentIndex
                       ? Theme.coreGrey6 : "transparent"
                border.width: index === root.currentIndex ? 1 : 0
                border.color: Theme.coreWhite

                property bool hovered: false

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 16
                    anchors.topMargin: 14
                    anchors.bottomMargin: 14
                    spacing: 12

                    AppIcon {
                        visible: entry.icon !== ""
                        source: entry.icon !== ""
                                ? "../assets/icons/loaders/" + entry.icon + ".svg"
                                : ""
                        size: 24
                        smooth: true
                    }

                    Text {
                        text: entry.name
                        color: Theme.coreWhite
                        font.pixelSize: 14
                        Layout.fillWidth: true
                        font.capitalization: Font.AllUppercase
                    }

                    AppIcon {
                        visible: index === root.currentIndex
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
                    onClicked: {
                        root.currentIndex = index
                        selectPopup.close()
                        root.changed(modelData)
                    }
                }
            }
        }
    }
}