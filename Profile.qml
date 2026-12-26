import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import Components
import Theme

Rectangle {
    id: page
    color: Theme.coreOffBlack

    property string editingProfile: ""

    MouseArea {
        anchors.fill: parent
        onClicked: page.forceActiveFocus()
        propagateComposedEvents: false
    }

    Keys.onDeletePressed: (event) => {
        var sel = appData.deletionSelection
        if (sel.length > 0 && sel.length < appData.profileNames.length)
            delConfirmDialog.open()
        event.accepted = true
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 16

        Text {
            text: "Profiles :"
            font.family: minecraftTenV2.name
            font.pixelSize: 32
            color: Theme.coreWhite
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }

        ListView {
            id: profileList
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 8
            clip: true
            model: appData.profileNames

            delegate: Rectangle {
                id: delegateRoot
                required property string modelData
                required property int index

                width: ListView.view.width
                height: 56
                color: Theme.coreGrey6
                border.width: index === appData.activeProfile ? 2 : 0
                border.color: Theme.coreWhite

                MouseArea {
                    anchors.fill: parent
                    onClicked: appData.activeProfile = index
                    onDoubleClicked: {
                        if (!appData.isMicrosoftAccount(modelData)) {
                            page.editingProfile = modelData
                            editProfileDialog.open()
                        }
                    }
                }

                Image {
                    x: 2
                    y: 2
                    width: 52
                    height: 52
                    source: appData.profileType(modelData) === "microsoft"
                            ? "assets/icons/microsoft.png"
                            : "assets/icons/profiles.png"
                    sourceSize.width: 24
                    sourceSize.height: 24
                    smooth: false
                }

                Column {
                    x: 70
                    spacing: 0
                    anchors.verticalCenter: parent.verticalCenter

                    Text {
                        text: modelData
                        color: Theme.coreWhite
                        font.pixelSize: 16
                    }
                    Text {
                        text: (index === appData.activeProfile ? "Active" : "Inactive")
                              + (appData.profileType(modelData) === "microsoft"
                                 ? " · Microsoft account" : " · Offline profile")
                        color: Theme.coreGrey2
                        font.italic: true
                        font.pixelSize: 10
                    }
                }

                AppCheckbox {
                    x: parent.width - 30
                    anchors.verticalCenter: parent.verticalCenter
                    checked: appData.deletionSelection.indexOf(modelData) !== -1
                    onToggled: appData.toggleCheckedForDeletion(modelData)
                }
            }
        }

        Row {
            spacing: 12
            Layout.fillWidth: true

            AppIcon {
                source: "../assets/icons/plus.svg"
                size: 28
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: addProfileDialog.open()
                }
            }

            AppIcon {
                source: "../assets/icons/edit.svg"
                size: 28
                enabled: appData.profileNames.length > 0
                         && !appData.isMicrosoftAccount(
                             appData.profileNames[appData.activeProfile] || "")
                opacity: enabled ? 1.0 : 0.4
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    enabled: parent.enabled
                    onClicked: {
                        page.editingProfile =
                            appData.profileNames[appData.activeProfile]
                        editProfileDialog.open()
                    }
                }
            }

            AppIcon {
                source: "../assets/icons/trash-can.svg"
                size: 28
                enabled: appData.deletionSelection.length > 0
                         && appData.deletionSelection.length < appData.profileNames.length
                opacity: enabled ? 1.0 : 0.4
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: delConfirmDialog.open()
                }
            }
        }
    }

    Dialog {
        id: addProfileDialog
        modal: true
        anchors.centerIn: parent
        width: 600
        height: 420
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 16

            Text {
                text: "Add a profile"
                font.family: minecraftTenV2.name
                font.pixelSize: 32
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            Row {
                spacing: 2
                Layout.alignment: Qt.AlignLeft
                Text {
                    text: "pseudo "
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    font.family: "Noto Sans"
                    font.pixelSize: 16
                }
                Text {
                    text: "*"
                    color: Theme.coreWarning2
                    font.weight: Font.Bold
                    font.family: "Noto Sans"
                    font.pixelSize: 16
                }
            }

            AppInput {
                id: pseudoInput
                Layout.fillWidth: true
                onActiveFocusChanged: {
                    if (!activeFocus)
                        valid = text !== ""
                }
            }

            Text {
                text: "Microsoft account"
                color: Theme.coreGrey1
                font.weight: Font.Bold
                font.family: "Noto Sans"
                font.pixelSize: 16
                Layout.fillWidth: true
            }

            AppButton {
                Layout.fillWidth: true
                text: msAuth.busy ? "Connexion en cours…" : "Sign in with Microsoft"
                enabled: !msAuth.busy
                onClicked: {
                    addProfileDialog.close()
                    msLoginDialog.open()
                    msAuth.startLogin()
                }
            }

            Text {
                text: "A Microsoft account gives access to online play and skins. "
                      + "You can also create an offline profile with the pseudo above."
                font.italic: true
                color: Theme.coreGrey2
                wrapMode: Text.WordWrap
                font.pixelSize: 10
                Layout.fillWidth: true
            }

            Item { Layout.fillHeight: true; Layout.fillWidth: true }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true

                AppButton {
                    text: "Cancel"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: addProfileDialog.close()
                }

                Item { Layout.fillWidth: true }

                AppButton {
                    text: "Confirm"
                    enabled: pseudoInput.text !== ""
                    onClicked: {
                        appData.addProfile(pseudoInput.text)
                        pseudoInput.text = ""
                        addProfileDialog.close()
                    }
                }
            }
        }
    }

    Dialog {
        id: msLoginDialog
        modal: true
        anchors.centerIn: parent
        width: 640
        height: 460
        closePolicy: Popup.CloseOnEscape

        contentItem: ColumnLayout {
            spacing: 14

            Text {
                text: "Microsoft account"
                font.family: minecraftTenV2.name
                font.pixelSize: 32
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                visible: msAuth.userCode !== ""
                text: "Open the Microsoft page and enter this code:"
                color: Theme.coreGrey1
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Rectangle {
                visible: msAuth.userCode !== ""
                Layout.fillWidth: true
                Layout.preferredHeight: 64
                color: Theme.coreGrey6
                border.color: Theme.coreGrey5
                border.width: 1

                Text {
                    anchors.centerIn: parent
                    text: msAuth.userCode
                    color: Theme.coreWhite
                    font.pixelSize: 32
                    font.bold: true
                    font.family: "Noto Sans"
                    font.letterSpacing: 4
                }
            }

            RowLayout {
                visible: msAuth.userCode !== ""
                spacing: 12
                Layout.fillWidth: true

                AppButton {
                    text: "Open Microsoft page"
                    onClicked: Qt.openUrlExternally(
                        msAuth.verificationUri || "https://www.microsoft.com/link")
                }

                AppButton {
                    text: "Copy code"
                    variant: "transparent"
                    onClicked: {
                        codeHelper.selectAll()
                        codeHelper.copy()
                        codeHelper.deselect()
                    }
                }

                Item { Layout.fillWidth: true }
            }

            TextEdit {
                id: codeHelper
                text: msAuth.userCode
                width: 1
                height: 1
                opacity: 0
            }

            Text {
                visible: msAuth.status !== ""
                text: msAuth.status
                color: Theme.coreGrey1
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Text {
                visible: msAuth.error !== ""
                text: msAuth.error
                color: Theme.coreWarning2
                wrapMode: Text.WordWrap
                Layout.fillWidth: true
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                AppButton {
                    text: "Cancel"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: {
                        msAuth.cancelLogin()
                        msLoginDialog.close()
                    }
                }

                Item { Layout.fillWidth: true }
            }
        }

        Connections {
            target: msAuth

            function onLoginFinished(success) {
                if (success)
                    msLoginDialog.close()
            }

            function onUserCodeChanged() {
                if (msAuth.userCode !== "" && msAuth.verificationUri !== "")
                    Qt.openUrlExternally(msAuth.verificationUri)
            }
        }

        onClosed: {
            if (msAuth.busy)
                msAuth.cancelLogin()
        }
    }

    Dialog {
        id: editProfileDialog
        modal: true
        anchors.centerIn: parent
        width: 600
        height: 280
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 16

            Text {
                text: "Edit profile"
                font.family: minecraftTenV2.name
                font.pixelSize: 32
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            Row {
                spacing: 2
                Layout.alignment: Qt.AlignLeft
                Text {
                    text: "pseudo "
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    font.family: "Noto Sans"
                    font.pixelSize: 16
                }
                Text {
                    text: "*"
                    color: Theme.coreWarning2
                    font.weight: Font.Bold
                    font.family: "Noto Sans"
                    font.pixelSize: 16
                }
            }

            AppInput {
                id: editInput
                Layout.fillWidth: true
                onActiveFocusChanged: {
                    if (!activeFocus)
                        valid = text !== ""
                }
            }

            Item { Layout.fillHeight: true; Layout.fillWidth: true }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true

                AppButton {
                    text: "Cancel"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: editProfileDialog.close()
                }

                Item { Layout.fillWidth: true }

                AppButton {
                    text: "Confirm"
                    enabled: editInput.text !== ""
                             && editInput.text !== page.editingProfile
                    onClicked: {
                        appData.renameProfile(page.editingProfile,
                                              editInput.text)
                        editProfileDialog.close()
                    }
                }
            }
        }
    }

    Dialog {
        id: delConfirmDialog
        modal: true
        anchors.centerIn: parent
        width: 500
        height: 340
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 16

            Text {
                text: "Delete selected profiles?"
                font.family: minecraftTenV2.name
                font.pixelSize: 28
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                text: "The following profiles will be permanently deleted:"
                color: Theme.coreGrey1
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Text {
                text: appData.deletionSelection.join(", ")
                color: Theme.coreWarning2
                font.weight: Font.Bold
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Item { Layout.fillHeight: true }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true

                AppButton {
                    text: "Cancel"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: delConfirmDialog.close()
                }

                Item { Layout.fillWidth: true }

                AppButton {
                    text: "Delete"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: {
                        appData.confirmDeletion()
                        delConfirmDialog.close()
                    }
                }
            }
        }
    }
}