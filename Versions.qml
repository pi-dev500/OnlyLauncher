import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import Components
import Theme

Rectangle {
    id: page
    color: Theme.coreOffBlack

    property var loaderModel: [
        { name: "Vanilla",      icon: "vanilla"      },
        { name: "Fabric",       icon: "fabric"       },
        { name: "Quilt",        icon: "quilt"        },
        { name: "LegacyFabric", icon: "fabric"       },
        { name: "NeoForge",     icon: "neoforge"     },
        { name: "Forge",        icon: "forge"        },
        { name: "Snapshot",     icon: "snapshot"     }
    ]

    readonly property var releaseIds: {
        var out = []
        var vs = versionStore.releases
        for (var i = 0; i < vs.length; i++)
            out.push(vs[i].id)
        return out
    }
    readonly property var snapshotIds: {
        var out = []
        var vs = versionStore.snapshots
        for (var i = 0; i < vs.length; i++)
            out.push(vs[i].id)
        return out
    }

    property int editingIndex: -1

    function loaderIndex(iconName) {
        for (var i = 0; i < loaderModel.length; i++) {
            if (loaderModel[i].icon === iconName)
                return i
        }
        return 0
    }

    function versionModelFor(loaderIcon) {
        return loaderIcon === "snapshot" ? snapshotIds : releaseIds
    }

    function isLoaderVersioned(loaderIcon) {
        return loaderIcon
                && loaderIcon !== "vanilla"
                && loaderIcon !== "snapshot"
    }

    function loaderVersionsFor(loaderIcon, mcVersion) {
        var l = versionStore.loaders
        if (!l || !isLoaderVersioned(loaderIcon))
            return []

        if (loaderIcon === "forge") {
            return (l.forge && l.forge[mcVersion]) ? l.forge[mcVersion] : []
        }

        if (loaderIcon === "neoforge") {
            var p = (mcVersion || "").split(".")
            if (p.length < 2 || p[0] !== "1")
                return []
            var minor = p[1]
            var patch = p.length >= 3 ? p[2] : "0"
            var prefix = minor + "." + patch + "."
            var all = l.neoforge || []
            var out = []
            for (var i = 0; i < all.length; i++) {
                if (all[i].indexOf(prefix) === 0)
                    out.push(all[i])
            }
            return out
        }

        return l[loaderIcon] || []
    }

    function buildQuickPlay(enabled, isMultiplayer, name, host, port) {
        if (!enabled)
            return {}
        if (isMultiplayer) {
            var p = parseInt(port)
            if (isNaN(p) || p < 1 || p > 65535)
                p = 25565
            return { "host": (host || "").trim(), "port": p }
        }
        return { "name": (name || "").trim() }
    }

    function fillQuickPlay(isMultiplayerOut, nameOut, hostOut, portOut, qp) {
        qp = qp || {}
        if (qp.host) {
            isMultiplayerOut.currentIndex = 1
            hostOut.text = qp.host
            portOut.text = String(qp.port || 25565)
            nameOut.text = ""
        } else if (qp.name) {
            isMultiplayerOut.currentIndex = 0
            nameOut.text = qp.name
            hostOut.text = ""
            portOut.text = "25565"
        } else {
            isMultiplayerOut.currentIndex = 0
            nameOut.text = ""
            hostOut.text = ""
            portOut.text = "25565"
        }
    }

    MouseArea {
        anchors.fill: parent
        onClicked: page.forceActiveFocus()
        propagateComposedEvents: false
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 16

        Text {
            text: "Versions :"
            font.family: minecraftTenV2.name
            font.pixelSize: 32
            color: Theme.coreWhite
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
        }

        AppGrid {
            id: versionGrid
            Layout.fillWidth: true
            Layout.fillHeight: true
            minCellWidth: 300
            maxCellWidth: 500
            cellHeight: 200
            gap: 16
            outerMargin: 0

            Repeater {
                model: appData.versions

                delegate: Rectangle {
                    required property var modelData
                    required property int index

                    width: versionGrid.computedCellWidth
                    height: versionGrid.cellHeight
                    color: "transparent"

                    MouseArea {
                        anchors.fill: parent
                        onClicked: appData.activeVersion = index
                    }

                    Rectangle {
                        anchors.fill: parent
                        anchors.margins: 10
                        color: Theme.coreGrey6
                        border.color: index === appData.activeVersion
                                      ? Theme.coreWhite
                                      : Theme.vanillaGrey3
                        border.width: 1

                        Image {
                            source: "assets/icons/loaders/"
                                    + modelData.modloader + ".png"
                            width: parent.width/3-10
                            height: parent.height-10
                            x: 5
                            y: 5
                            fillMode: Image.PreserveAspectFit
                        }
                        Text {
                            x: parent.width/3+5
                            y: parent.height/2-height
                            width: parent.width/3*2
                            text: modelData.name
                            color: Theme.coreWhite
                            font.pixelSize: 25
                            font.bold: true
                            font.family: minecraftTenV2.name
                            elide: Text.ElideRight
                        }
                        Text {
                            x: parent.width/3+5
                            y: parent.height/2+5
                            width: parent.width/3*2
                            color: Theme.coreGrey2
                            font.pixelSize: 12
                            text: {
                                var v = modelData.version || ""
                                var ml = modelData.modloader || "vanilla"
                                if (ml === "vanilla" || ml === "snapshot")
                                    return v
                                var lv = modelData.loaderVersion || ""
                                return v + "\n" + ml + (lv ? " " + lv : "")
                            }
                        }

                        Text {
                            x: parent.width/3+5
                            y: parent.height-22
                            width: parent.width/3*2
                            color: Theme.vanillaGrey3
                            font.italic: true
                            font.pixelSize: 10
                            elide: Text.ElideRight
                            visible: {
                                var qp = modelData.quick_play || {}
                                return modelData.enable_quick_play
                                    && (qp.host || qp.name)
                            }
                            text: {
                                var qp = modelData.quick_play || {}
                                if (qp.host)
                                    return "Quick Play: " + qp.host
                                        + ":" + (qp.port || 25565)
                                return "Quick Play: " + qp.name
                            }
                        }

                        Text {
                            visible: index === appData.activeVersion
                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.rightMargin: 10
                            anchors.topMargin: 10
                            text: "Active"
                            color: Theme.vanillaGrey3
                            font.italic: true
                            font.pixelSize: 11
                        }

                        Row {
                            spacing: 8
                            x: parent.width-width-5
                            y: parent.height-height-5
                            AppIcon {
                                source: "../assets/icons/edit.svg"
                                size: 20
                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        page.editingIndex = index
                                        editNameInput.text = modelData.name
                                        editLoaderSelect.currentIndex =
                                            page.loaderIndex(modelData.modloader)
                                        editVersionSelect.text = modelData.version
                                        editLoaderVersionSelect.text =
                                            modelData.loaderVersion || ""
                                        editIsolatedCheck.checked =
                                            modelData.isolated || false
                                        editDemoCheck.checked =
                                            modelData.enable_demo || false
                                        editMultiplayerCheck.checked =
                                            modelData.enable_multiplayer !== false
                                        editChatCheck.checked =
                                            modelData.enable_chat !== false
                                        editQuickPlayCheck.checked =
                                            modelData.enable_quick_play || false
                                        page.fillQuickPlay(
                                            editQuickPlayType,
                                            editQuickPlayName,
                                            editQuickPlayHost,
                                            editQuickPlayPort,
                                            modelData.quick_play || {})
                                        editVersionDialog.open()
                                    }
                                }
                            }

                            AppIcon {
                                source: "../assets/icons/trash-can.svg"
                                size: 20
                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        page.editingIndex = index
                                        deleteVersionDialog.open()
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        Text {
            visible: appData.versions.length === 0
            text: "No versions yet — click + to add one."
            color: Theme.coreGrey2
            font.italic: true
            Layout.alignment: Qt.AlignHCenter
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
                    onClicked: addVersionDialog.open()
                }
            }
        }
    }

    // ---- Dialog : ajouter ----
    Dialog {
        id: addVersionDialog
        modal: true
        anchors.centerIn: parent
        width: 640
        height: 820
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 12

            Text {
                text: "Add a version"
                font.family: minecraftTenV2.name
                font.pixelSize: 32
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Name"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: addNameInput
                    Layout.fillWidth: true
                    placeholderText: "My modded version"
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Loader"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppSelect {
                    id: addLoaderSelect
                    Layout.fillWidth: true
                    model: page.loaderModel
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Minecraft version"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppTextSelect {
                    id: addVersionSelect
                    Layout.fillWidth: true
                    placeholderText: "e.g. 1.21.4"
                    model: page.versionModelFor(
                        addLoaderSelect.currentValue
                        ? addLoaderSelect.currentValue.icon : "")
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: page.isLoaderVersioned(
                    addLoaderSelect.currentValue
                    ? addLoaderSelect.currentValue.icon : "")
                Text {
                    text: "Loader version"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppTextSelect {
                    id: addLoaderVersionSelect
                    Layout.fillWidth: true
                    placeholderText: "select build"
                    model: page.loaderVersionsFor(
                        addLoaderSelect.currentValue
                        ? addLoaderSelect.currentValue.icon : "",
                        addVersionSelect.text)
                }
            }

            Text {
                visible: page.isLoaderVersioned(
                             addLoaderSelect.currentValue
                             ? addLoaderSelect.currentValue.icon : "")
                         && addVersionSelect.text !== ""
                         && addVersionSelect.valid
                         && addLoaderVersionSelect.model.length === 0
                text: "No build available for this Minecraft version."
                color: Theme.coreWarning2
                font.italic: true
                font.pixelSize: 11
                Layout.fillWidth: true
            }

            // ---- Launch options ----
            Text {
                text: "Launch options"
                color: Theme.coreGrey1
                font.weight: Font.Bold
                Layout.fillWidth: true
                Layout.topMargin: 8
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: addIsolatedCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Isolate version folder (separate .minecraft)"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: addDemoCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Demo mode"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: addMultiplayerCheck
                    checked: true
                    onToggled: checked = !checked
                }
                Text {
                    text: "Allow multiplayer"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: addChatCheck
                    checked: true
                    onToggled: checked = !checked
                }
                Text {
                    text: "Enable chat features"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: addQuickPlayCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Quick Play (auto-join at launch)"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: addQuickPlayCheck.checked
                Text {
                    text: "Quick Play type"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppSelect {
                    id: addQuickPlayType
                    Layout.fillWidth: true
                    model: ["Solo", "Multiplayer"]
                    currentIndex: 0
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: addQuickPlayCheck.checked
                       && addQuickPlayType.currentIndex === 0
                Text {
                    text: "World name"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: addQuickPlayName
                    Layout.fillWidth: true
                    placeholderText: "My world"
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: addQuickPlayCheck.checked
                       && addQuickPlayType.currentIndex === 1
                Text {
                    text: "Server address"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: addQuickPlayHost
                    Layout.fillWidth: true
                    placeholderText: "mc.example.com"
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: addQuickPlayCheck.checked
                       && addQuickPlayType.currentIndex === 1
                Text {
                    text: "Port"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: addQuickPlayPort
                    Layout.fillWidth: true
                    text: "25565"
                    validator: IntValidator { bottom: 1; top: 65535 }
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
                    onClicked: addVersionDialog.close()
                }
                Item { Layout.fillWidth: true }
                AppButton {
                    text: "Confirm"
                    enabled: {
                        if (addNameInput.text === "") return false
                        if (addVersionSelect.text === "") return false
                        if (!addVersionSelect.valid) return false
                        var l = addLoaderSelect.currentValue
                        var icon = l ? l.icon : "vanilla"
                        if (page.isLoaderVersioned(icon)) {
                            var m = page.loaderVersionsFor(
                                icon, addVersionSelect.text)
                            if (m.length > 0)
                                return addLoaderVersionSelect.text !== ""
                                    && addLoaderVersionSelect.valid
                        }
                        return true
                    }
                    onClicked: {
                        var icon = addLoaderSelect.currentValue.icon
                        var lv = page.isLoaderVersioned(icon)
                                ? addLoaderVersionSelect.text : ""
                        var isMulti = addQuickPlayType.currentIndex === 1
                        var qp = page.buildQuickPlay(
                            addQuickPlayCheck.checked,
                            isMulti,
                            addQuickPlayName.text,
                            addQuickPlayHost.text,
                            addQuickPlayPort.text)
                        appData.addVersion({
                            "name": addNameInput.text,
                            "version": addVersionSelect.text,
                            "modloader": icon,
                            "loaderVersion": lv,
                            "isolated": addIsolatedCheck.checked,
                            "enable_demo": addDemoCheck.checked,
                            "enable_multiplayer": addMultiplayerCheck.checked,
                            "enable_chat": addChatCheck.checked,
                            "enable_quick_play": addQuickPlayCheck.checked,
                            "quick_play": qp
                        })
                        addNameInput.text = ""
                        addVersionSelect.text = ""
                        addLoaderVersionSelect.text = ""
                        addLoaderSelect.currentIndex = 0
                        addIsolatedCheck.checked = false
                        addDemoCheck.checked = false
                        addMultiplayerCheck.checked = true
                        addChatCheck.checked = true
                        addQuickPlayCheck.checked = false
                        addQuickPlayType.currentIndex = 0
                        addQuickPlayName.text = ""
                        addQuickPlayHost.text = ""
                        addQuickPlayPort.text = "25565"
                        addVersionDialog.close()
                    }
                }
            }
        }
    }

    // ---- Dialog : éditer ----
    Dialog {
        id: editVersionDialog
        modal: true
        anchors.centerIn: parent
        width: 640
        height: 820
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 12

            Text {
                text: "Edit version"
                font.family: minecraftTenV2.name
                font.pixelSize: 32
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Name"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: editNameInput
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Loader"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppSelect {
                    id: editLoaderSelect
                    Layout.fillWidth: true
                    model: page.loaderModel
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                Text {
                    text: "Minecraft version"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppTextSelect {
                    id: editVersionSelect
                    Layout.fillWidth: true
                    model: page.versionModelFor(
                        editLoaderSelect.currentValue
                        ? editLoaderSelect.currentValue.icon : "")
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: page.isLoaderVersioned(
                    editLoaderSelect.currentValue
                    ? editLoaderSelect.currentValue.icon : "")
                Text {
                    text: "Loader version"
                    color: Theme.coreGrey1
                    font.weight: Font.Bold
                    Layout.preferredWidth: 150
                }
                AppTextSelect {
                    id: editLoaderVersionSelect
                    Layout.fillWidth: true
                    placeholderText: "select build"
                    model: page.loaderVersionsFor(
                        editLoaderSelect.currentValue
                        ? editLoaderSelect.currentValue.icon : "",
                        editVersionSelect.text)
                }
            }

            Text {
                text: "Launch options"
                color: Theme.coreGrey1
                font.weight: Font.Bold
                Layout.fillWidth: true
                Layout.topMargin: 8
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: editIsolatedCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Isolate version folder (separate .minecraft)"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: editDemoCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Demo mode"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: editMultiplayerCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Allow multiplayer"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: editChatCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Enable chat features"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 10
                Layout.fillWidth: true
                AppCheckbox {
                    id: editQuickPlayCheck
                    onToggled: checked = !checked
                }
                Text {
                    text: "Quick Play (auto-join at launch)"
                    color: Theme.coreGrey1
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: editQuickPlayCheck.checked
                Text {
                    text: "Quick Play type"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppSelect {
                    id: editQuickPlayType
                    Layout.fillWidth: true
                    model: ["Solo", "Multiplayer"]
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: editQuickPlayCheck.checked
                       && editQuickPlayType.currentIndex === 0
                Text {
                    text: "World name"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: editQuickPlayName
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: editQuickPlayCheck.checked
                       && editQuickPlayType.currentIndex === 1
                Text {
                    text: "Server address"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: editQuickPlayHost
                    Layout.fillWidth: true
                }
            }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                visible: editQuickPlayCheck.checked
                       && editQuickPlayType.currentIndex === 1
                Text {
                    text: "Port"
                    color: Theme.coreGrey1
                    Layout.preferredWidth: 150
                }
                AppInput {
                    id: editQuickPlayPort
                    Layout.fillWidth: true
                    validator: IntValidator { bottom: 1; top: 65535 }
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
                    onClicked: editVersionDialog.close()
                }
                Item { Layout.fillWidth: true }
                AppButton {
                    text: "Confirm"
                    enabled: {
                        if (editNameInput.text === "") return false
                        if (editVersionSelect.text === "") return false
                        if (!editVersionSelect.valid) return false
                        if (page.editingIndex < 0) return false
                        var l = editLoaderSelect.currentValue
                        var icon = l ? l.icon : "vanilla"
                        if (page.isLoaderVersioned(icon)) {
                            var m = page.loaderVersionsFor(
                                icon, editVersionSelect.text)
                            if (m.length > 0)
                                return editLoaderVersionSelect.text !== ""
                                    && editLoaderVersionSelect.valid
                        }
                        return true
                    }
                    onClicked: {
                        var icon = editLoaderSelect.currentValue.icon
                        var lv = page.isLoaderVersioned(icon)
                                ? editLoaderVersionSelect.text : ""
                        var isMulti = editQuickPlayType.currentIndex === 1
                        var qp = page.buildQuickPlay(
                            editQuickPlayCheck.checked,
                            isMulti,
                            editQuickPlayName.text,
                            editQuickPlayHost.text,
                            editQuickPlayPort.text)
                        appData.updateVersion(
                            page.editingIndex,
                            {
                                "name": editNameInput.text,
                                "version": editVersionSelect.text,
                                "modloader": icon,
                                "loaderVersion": lv,
                                "isolated": editIsolatedCheck.checked,
                                "enable_demo": editDemoCheck.checked,
                                "enable_multiplayer": editMultiplayerCheck.checked,
                                "enable_chat": editChatCheck.checked,
                                "enable_quick_play": editQuickPlayCheck.checked,
                                "quick_play": qp
                            })
                        editVersionDialog.close()
                    }
                }
            }
        }
    }

    // ---- Dialog : supprimer ----
    Dialog {
        id: deleteVersionDialog
        modal: true
        anchors.centerIn: parent
        width: 500
        height: 240
        closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

        contentItem: ColumnLayout {
            spacing: 16

            Text {
                text: "Delete version?"
                font.family: minecraftTenV2.name
                font.pixelSize: 28
                color: Theme.coreWhite
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                text: {
                    if (page.editingIndex < 0
                            || page.editingIndex >= appData.versions.length)
                        return ""
                    var v = appData.versions[page.editingIndex]
                    return "This will permanently delete \"" + v.name
                           + "\" (" + v.version + ")."
                }
                color: Theme.coreGrey1
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Item { Layout.fillHeight: true; Layout.fillWidth: true }

            RowLayout {
                spacing: 12
                Layout.fillWidth: true
                AppButton {
                    text: "Cancel"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: deleteVersionDialog.close()
                }
                Item { Layout.fillWidth: true }
                AppButton {
                    text: "Delete"
                    variant: "transparent"
                    transparentColor: Theme.coreWarning2
                    onClicked: {
                        appData.removeVersion(page.editingIndex)
                        deleteVersionDialog.close()
                    }
                }
            }
        }
    }
}