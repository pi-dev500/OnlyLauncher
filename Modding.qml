import QtQuick
import QtQuick.Layouts
import QtQuick.Controls
import Components
import Theme

Rectangle {
    id: page
    color: Theme.coreOffBlack

    signal requestTab(string tab)

    property string activeTab: "modrinth"
    property string searchQuery: ""
    property int searchPage: 0
    property int pageSize: 20
    property string sortBy: "relevance"

    property var selectedCategories: []
    property var selectedEnvs: []

    readonly property var searchResults: modding.results
    readonly property int totalHits: modding.totalHits
    readonly property bool loading: modding.loading
    readonly property string error: modding.error
    readonly property var installedMods: modding.installed
    readonly property bool needsCurseforgeKey: modding.needsCurseforgeKey

    readonly property string currentCategory:
        selectedCategories.length > 0 ? selectedCategories[0] : ""

    readonly property var activeVersion: {
        var vs = appData.versions
        var idx = appData.activeVersion
        if (idx < 0 || idx >= vs.length)
            return null
        return vs[idx]
    }
    readonly property string autoMcVersion:
        activeVersion ? (activeVersion.version || "") : ""
    readonly property string autoLoader:
        activeVersion ? (activeVersion.modloader || "vanilla") : "vanilla"
    readonly property bool autoLoaderSupported:
        autoLoader !== "vanilla" && autoLoader !== "snapshot"

    readonly property bool canInstallCurrent: {
        if (!activeVersion) return false
        if (currentCategory === "") return true
        return modding.canInstall(currentCategory)
    }

    readonly property var categories: [
        { key: "mods",      label: "Mods",       modrinth: "mod",          curseforge: 6    },
        { key: "modpacks",  label: "Modpacks",   modrinth: "modpack",      curseforge: 4471 },
        { key: "shaders",   label: "Shaders",    modrinth: "shader",       curseforge: 6552 },
        { key: "textures",  label: "Textures",   modrinth: "resourcepack", curseforge: 12   },
        { key: "datapacks", label: "Data packs", modrinth: "datapack",     curseforge: 6945 }
    ]
    readonly property var sortOptionsModrinth: [
        { key: "relevance", label: "Relevance" },
        { key: "downloads", label: "Downloads" },
        { key: "follows",   label: "Follows"   },
        { key: "newest",    label: "Newest"    },
        { key: "updated",   label: "Updated"   }
    ]
    readonly property var sortOptionsCurseforge: [
        { key: "1",  label: "Featured"        },
        { key: "2",  label: "Popularity"      },
        { key: "3",  label: "Last Updated"    },
        { key: "6",  label: "Total Downloads" },
        { key: "11", label: "Release Date"    }
    ]
    readonly property var sortOptions:
        activeTab === "curseforge" ? sortOptionsCurseforge : sortOptionsModrinth
    readonly property var envOptions: [
        { key: "any",    label: "Any"    },
        { key: "client", label: "Client" },
        { key: "server", label: "Server" }
    ]

    function modKey(mod) {
        return (mod.category || "") + "/"
                + (mod.source || activeTab) + ":"
                + (mod.slug || mod.id)
    }

    function sortIndexFor(key) {
        var opts = sortOptions
        for (var i = 0; i < opts.length; i++)
            if (opts[i].key === key) return i
        return 0
    }

    function runSearch() {
        if (activeTab === "installed") return
        var category = selectedCategories.length > 0
                       ? selectedCategories[0] : ""
        var env = selectedEnvs.length > 0
                  ? selectedEnvs[0] : "any"
        modding.search(activeTab, searchQuery, category, sortBy, env,
                       autoMcVersion, autoLoader, searchPage, pageSize)
    }

    function selectTab(tab) {
        if (tab === activeTab) return
        activeTab = tab
        if (tab === "modrinth")        sortBy = sortOptionsModrinth[0].key
        else if (tab === "curseforge") sortBy = sortOptionsCurseforge[0].key
        searchPage = 0
        if (tab !== "installed") runSearch()
    }

    function installMod(mod) {
        var category = mod.category || "mods"
        if (category === "modpacks") {
            modding.installModpack({
                "source": mod.source,
                "id": mod.id,
                "slug": mod.slug,
                "name": mod.name,
                "category": category
            })
            return
        }
        if (!modding.canInstall(category))
            return
        modding.installMod({
            "source": mod.source,
            "id": mod.id,
            "slug": mod.slug,
            "name": mod.name,
            "category": category
        })
    }

    function removeInstalledMod(file) {
        if (!file)
            return
        modding.removeInstalled(file)
    }

    function resetFilters() {
        selectedCategories = []
        selectedEnvs = []
        sortBy = activeTab === "curseforge"
                 ? sortOptionsCurseforge[0].key
                 : sortOptionsModrinth[0].key
        searchPage = 0
        runSearch()
    }

    Component.onCompleted: runSearch()

    TextMetrics {
        id: resultTextMetrics
        font.family: minecraftTenV2.name
        font.pixelSize: 28
        font.letterSpacing: -0.54
        text: searchInput.text
            ? ("Result for \"" + searchInput.text + "\"")
            : ""
    }

    MouseArea {
        anchors.fill: parent
        onClicked: page.forceActiveFocus()
        propagateComposedEvents: false
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 40
            color: Theme.coreGrey6

            Row {
                width: parent.width
                height: 40

                ModdingNavButton {
                    active: page.activeTab === "modrinth"
                    text: "Modrinth"
                    iconName: "modrinth"
                    onClicked: page.selectTab("modrinth")
                }
                ModdingNavButton {
                    active: page.activeTab === "curseforge"
                    text: "CurseForge"
                    iconName: "curseforge"
                    onClicked: page.selectTab("curseforge")
                }
                ModdingNavButton {
                    active: page.activeTab === "installed"
                    text: "Installed (" + page.installedMods.length + ")"
                    iconName: "installed"
                    onClicked: page.selectTab("installed")
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.leftMargin: 16
            Layout.rightMargin: 16
            Layout.topMargin: 12
            Layout.bottomMargin: 16
            spacing: 10

            SearchInput {
                id: searchInput
                Layout.alignment: Qt.AlignHCenter
                Layout.preferredHeight: height
                text: page.searchQuery
                placeholderText: "Search mods…"
                onAccepted: {
                    page.searchQuery = text
                    page.searchPage = 0
                    page.runSearch()
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 40
                visible: page.activeTab === "curseforge" && page.needsCurseforgeKey
                color: "transparent"
                border.color: Theme.coreWarning2
                border.width: 1

                Row {
                    x: 12
                    y: (parent.height - height) / 2
                    width: parent.width - 24

                    Text {
                        width: parent.width - 80
                        text: "CurseForge API key missing or invalid. Configure it in "
                        color: Theme.coreWhite
                        font.pixelSize: 12
                        elide: Text.ElideRight
                        verticalAlignment: Text.AlignVCenter
                    }

                    AppSmallLink {
                        text: "Options"
                        href: ""
                        onClicked: page.requestTab("options")
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.preferredHeight: 40
                visible: page.activeTab !== "installed"
                         && page.currentCategory !== ""
                         && !modding.canInstall(page.currentCategory)
                color: Theme.coreGrey5
                border.color: Theme.coreWarning2
                border.width: 1

                Text {
                    anchors.fill: parent
                    anchors.margins: 12
                    text: "Cannot install \"" + page.currentCategory
                        + "\" on this version. "
                        + "Select a Fabric, Quilt, Forge or NeoForge version in Versions."
                    color: Theme.coreWhite
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                    verticalAlignment: Text.AlignVCenter
                }
            }

            Item {
                Layout.fillWidth: true
                Layout.fillHeight: true

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8
                    visible: page.activeTab !== "installed"

                    RowLayout {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 64
                        spacing: 16

                        Text {
                            id: resultText

                            text: searchInput.text
                                ? ("Result for \"" + searchInput.text + "\"")
                                : ""

                            property real availableTextWidth: Math.max(
                                0,
                                parent.width
                                - resultCount.width
                                - sortByLabel.width
                                - sortBySelect.width
                                - filterOpen.width
                                - parent.spacing * 5
                            )

                            font.pixelSize: resultTextMetrics.advanceWidth > 0
                                ? Math.max(1, Math.min(
                                    28,
                                    28 * availableTextWidth / resultTextMetrics.advanceWidth
                                ))
                                : 28

                            font.letterSpacing: -0.54

                            Layout.preferredWidth: Math.min(
                                availableTextWidth,
                                resultTextMetrics.advanceWidth * font.pixelSize / 28
                            )
                            Layout.maximumWidth: availableTextWidth
                            Layout.minimumWidth: 0
                            Layout.preferredHeight: 36

                            font.family: minecraftTenV2.name
                            wrapMode: Text.NoWrap
                            elide: Text.ElideRight
                            color: Theme.coreWhite
                            verticalAlignment: Text.AlignVCenter
                        }

                        Text {
                            id: resultCount
                            text: page.totalHits.toString()
                            font.pixelSize: 18
                            font.family: minecraftSevenV2.name
                            color: Theme.coreGrey3
                            Layout.alignment: Qt.AlignVCenter
                        }

                        Item { Layout.fillWidth: true }

                        Text {
                            id: sortByLabel
                            text: "SORT BY:"
                            font.pixelSize: 14
                            font.weight: 700
                            color: Theme.coreWhite
                            Layout.alignment: Qt.AlignVCenter
                        }

                        AppSelect {
                            id: sortBySelect
                            Layout.preferredWidth: 173
                            Layout.preferredHeight: 41
                            Layout.alignment: Qt.AlignVCenter
                            model: page.sortOptions.map(function(o) {
                                return { name: o.label, icon: "", key: o.key }
                            })
                            currentIndex: page.sortIndexFor(page.sortBy)
                            onChanged: function(value) {
                                if (value && value.key) {
                                    page.sortBy = value.key
                                    page.searchPage = 0
                                    page.runSearch()
                                }
                            }
                        }

                        Rectangle {
                            id: filterOpen
                            Layout.preferredWidth: 125
                            Layout.preferredHeight: 41
                            Layout.alignment: Qt.AlignVCenter
                            color: filterMouse.containsMouse
                                   ? Theme.coreGrey6 : "transparent"

                            Row {
                                anchors.fill: parent
                                anchors.leftMargin: 12
                                anchors.rightMargin: 12
                                spacing: 12

                                Text {
                                    text: "Filters"
                                    color: Theme.coreWhite
                                    font.pixelSize: 14
                                    verticalAlignment: Text.AlignVCenter
                                    font.capitalization: Font.AllUppercase
                                    height: parent.height
                                }

                                AppIcon {
                                    source: "../assets/icons/filter.svg"
                                    size: 24
                                    color: Theme.coreWhite
                                    y: (parent.height - height) / 2
                                }
                            }

                            MouseArea {
                                id: filterMouse
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: filterAside.toggle()
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.loading
                        text: "Searching..."
                        color: Theme.coreGrey2
                        font.italic: true
                        horizontalAlignment: Text.AlignHCenter
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.error !== ""
                        text: page.error
                        color: Theme.coreWarning2
                        wrapMode: Text.WordWrap
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: modding.installStatus !== ""
                        text: modding.installStatus
                        color: Theme.coreGrey1
                        wrapMode: Text.WordWrap
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: modding.installError !== ""
                        text: modding.installError
                        color: Theme.coreWarning2
                        wrapMode: Text.WordWrap
                    }

                    AppScrollable {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        visible: !page.loading && page.searchResults.length > 0

                        Column {
                            width: parent.width
                            spacing: 8

                            Repeater {
                                model: page.searchResults

                                delegate: ModCard {
                                    width: parent.width
                                    mod: modelData
                                    onInstallRequested: page.installMod(modelData)
                                    canInstall: modelData.category === "modpacks"
                                                 ? !modding.installBusy
                                                 : modding.canInstall(modelData.category || "mods")
                                }
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: !page.loading && page.error === ""
                                 && page.searchResults.length === 0
                        text: "No results. Try a different search or filters."
                        color: Theme.coreGrey2
                        font.italic: true
                        horizontalAlignment: Text.AlignHCenter
                    }

                    Row {
                        Layout.alignment: Qt.AlignHCenter
                        spacing: 16
                        visible: !page.loading && page.totalHits > page.pageSize

                        AppIcon {
                            source: "../assets/icons/chevron-left.svg"
                            size: 14
                            color: enabled ? Theme.coreWhite : Theme.coreGrey2
                            enabled: page.searchPage > 0
                            opacity: enabled ? 1 : 0.4
                            y: (parent.height - height) / 2

                            MouseArea {
                                anchors.fill: parent
                                enabled: parent.enabled
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    page.searchPage--
                                    page.runSearch()
                                }
                            }
                        }

                        Rectangle {
                            width: 40
                            height: 40
                            border.width: 1
                            border.color: Theme.coreGreen2
                            color: "transparent"

                            Text {
                                text: (page.searchPage + 1).toString()
                                color: Theme.coreWhite
                                x: (parent.width - width) / 2
                                y: (parent.height - height) / 2
                                font.pixelSize: 16
                            }
                        }

                        Text {
                            text: "of"
                            color: Theme.coreWhite
                            y: (parent.height - height) / 2
                            font.pixelSize: 16
                        }

                        Rectangle {
                            width: 40
                            height: 40
                            border.width: 1
                            border.color: Theme.coreWhite
                            color: "transparent"

                            Text {
                                text: Math.max(1, Math.ceil(page.totalHits / page.pageSize)).toString()
                                color: Theme.coreWhite
                                x: (parent.width - width) / 2
                                y: (parent.height - height) / 2
                                font.pixelSize: 16
                            }
                        }

                        AppIcon {
                            source: "../assets/icons/chevron-right.svg"
                            size: 14
                            color: enabled ? Theme.coreWhite : Theme.coreGrey2
                            enabled: (page.searchPage + 1) * page.pageSize < page.totalHits
                            y: (parent.height - height) / 2

                            MouseArea {
                                anchors.fill: parent
                                enabled: parent.enabled
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    page.searchPage++
                                    page.runSearch()
                                }
                            }
                        }
                    }
                }

                ColumnLayout {
                    anchors.fill: parent
                    spacing: 8
                    visible: page.activeTab === "installed"

                    Text {
                        Layout.fillWidth: true
                        text: "Installed mods — format: category/source:slug (e.g. textures/modrinth:fresh-animations)"
                        color: Theme.coreGrey2
                        font.italic: true
                        font.pixelSize: 11
                        wrapMode: Text.WordWrap
                    }

                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        model: page.installedMods
                        spacing: 4

                        delegate: Rectangle {
                            required property var modelData
                            required property int index

                            width: ListView.view.width
                            height: 50
                            color: Theme.coreGrey6
                            border.color: Theme.vanillaGrey3
                            border.width: 1

                            RowLayout {
                                anchors.fill: parent
                                anchors.margins: 8
                                spacing: 8

                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.name || modelData.file || "?"
                                    color: Theme.coreWhite
                                    font.pixelSize: 14
                                    elide: Text.ElideRight
                                }

                                Rectangle {
                                    Layout.preferredWidth: 80
                                    Layout.preferredHeight: 30
                                    color: Theme.coreGrey6
                                    border.color: Theme.vanillaGrey3
                                    border.width: 1

                                    Text {
                                        anchors.centerIn: parent
                                        text: modelData.enabled !== false ? "Disable" : "Enable"
                                        color: Theme.coreWhite
                                        font.pixelSize: 12
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: modding.toggleInstalled(modelData.file)
                                    }
                                }

                                Rectangle {
                                    Layout.preferredWidth: 90
                                    Layout.preferredHeight: 30
                                    color: Theme.coreWarning2
                                    border.color: Theme.coreWhite
                                    border.width: 1

                                    Text {
                                        anchors.centerIn: parent
                                        text: "Remove"
                                        color: Theme.coreWhite
                                        font.pixelSize: 12
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: modding.removeInstalled(modelData.file)
                                    }
                                }
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        visible: page.installedMods.length === 0
                        text: "No mods installed yet."
                        color: Theme.coreGrey2
                        font.italic: true
                        horizontalAlignment: Text.AlignHCenter
                    }
                }
            }
        }
    }

    FilterAside {
        id: filterAside
        results: page.totalHits
        reset: function() { page.resetFilters() }

        ModdingAppDisclosure {
            id: categoryDisclosure
            title: "Category"
            expanded: true
            isClearable: page.selectedCategories.length > 0
            count: page.selectedCategories.length
            onClearRequested: {
                page.selectedCategories = []
                page.searchPage = 0
                page.runSearch()
            }

            ModdingSelectionList {
                Layout.fillWidth: true
                options: page.categories.map(function(c) {
                    return { key: c.key, label: c.label }
                })
                selectedKeys: page.selectedCategories
                onSelectionChanged: function(keys) {
                    page.selectedCategories = keys
                    page.searchPage = 0
                    page.runSearch()
                }
            }
        }

        ModdingAppDisclosure {
            id: envDisclosure
            title: "Environment"
            expanded: true
            visible: page.activeTab === "modrinth"
            isClearable: page.selectedEnvs.length > 0
            count: page.selectedEnvs.length
            onClearRequested: {
                page.selectedEnvs = []
                page.searchPage = 0
                page.runSearch()
            }

            ModdingSelectionList {
                Layout.fillWidth: true
                options: page.envOptions.map(function(o) {
                    return { key: o.key, label: o.label }
                })
                selectedKeys: page.selectedEnvs
                onSelectionChanged: function(keys) {
                    page.selectedEnvs = keys
                    page.searchPage = 0
                    page.runSearch()
                }
            }
        }

        Item {
            Layout.fillHeight: true
        }

        Text {
            Layout.fillWidth: true
            text: {
                var parts = []
                if (page.autoMcVersion) parts.push("MC " + page.autoMcVersion)
                if (page.autoLoaderSupported) parts.push(page.autoLoader)
                return parts.length > 0
                    ? "Auto-filter: " + parts.join(" · ")
                    : "No active version — no auto-filter applied"
            }
            color: Theme.coreGrey2
            font.italic: true
            font.pixelSize: 11
        }
    }
}