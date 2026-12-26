import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Components
import Theme

Rectangle {
    color: Theme.coreOffBlack
    id: page

    MouseArea {
        anchors.fill: parent
        onClicked: page.forceActiveFocus()
        propagateComposedEvents: false
    }

    AppScrollable {
        anchors.fill: parent

        ColumnLayout {
            x: 10
            width: parent.width - 20
            spacing: 16

            // ============================================================
            // AppButton
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Buttons"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: buttonsGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "Default",       code: "AppButton {\n    text: \"Default\"\n}",                                          text: "Default",       variant: ""            },
                        { title: "Orange",        code: "AppButton {\n    text: \"Orange\"\n    variant: \"orange\"\n}",                 text: "Orange",        variant: "orange"      },
                        { title: "Gold",          code: "AppButton {\n    text: \"Gold\"\n    variant: \"gold\"\n}",                     text: "Gold",          variant: "gold"        },
                        { title: "Light blue",    code: "AppButton {\n    text: \"Light blue\"\n    variant: \"lightblue\"\n}",         text: "Light blue",    variant: "lightblue"   },
                        { title: "White",         code: "AppButton {\n    text: \"White\"\n    variant: \"white\"\n}",                   text: "White",         variant: "white"       },
                        { title: "Light orange",  code: "AppButton {\n    text: \"Light orange\"\n    variant: \"lightorange\"\n}",     text: "Light orange",  variant: "lightorange" },
                        { title: "Grey",          code: "AppButton {\n    text: \"Grey\"\n    variant: \"grey\"\n}",                     text: "Grey",          variant: "grey"        },
                        { title: "Violet",        code: "AppButton {\n    text: \"Violet\"\n    variant: \"violet\"\n}",                 text: "Violet",        variant: "violet"      },
                        { title: "Blue",          code: "AppButton {\n    text: \"Blue\"\n    variant: \"blue\"\n}",                     text: "Blue",          variant: "blue"        },
                        { title: "Transparent",   code: "AppButton {\n    text: \"Transparent\"\n    variant: \"transparent\"\n}",       text: "Transparent",   variant: "transparent" },
                        { title: "With icon (right)", code: "AppButton {\n    text: \"Play\"\n    iconSource: \"../assets/icons/play.svg\"\n}", text: "Play", iconSource: "../assets/icons/play.svg", iconPosition: "right" },
                        { title: "With icon (left)",  code: "AppButton {\n    text: \"Play\"\n    iconSource: \"../assets/icons/play.svg\"\n    iconPosition: \"left\"\n}", text: "Play", iconSource: "../assets/icons/play.svg", iconPosition: "left" },
                        { title: "With iconText",     code: "AppButton {\n    text: \"Continue\"\n    iconText: \"→\"\n}", text: "Continue", iconText: "→" },
                        { title: "Disabled",          code: "AppButton {\n    text: \"Disabled\"\n    enabled: false\n}", text: "Disabled", enabled: false }
                    ]

                    delegate: ComponentsCard {
                        width: buttonsGrid.computedCellWidth
                        height: buttonsGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppButton {
                            text: modelData.text
                            variant: modelData.variant !== undefined ? modelData.variant : ""
                            iconText: modelData.iconText !== undefined ? modelData.iconText : ""
                            iconSource: modelData.iconSource !== undefined ? modelData.iconSource : ""
                            iconPosition: modelData.iconPosition !== undefined ? modelData.iconPosition : "right"
                            enabled: modelData.enabled !== undefined ? modelData.enabled : true
                        }
                    }
                }
            }

            // ============================================================
            // AppInput (grille dédiée)
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Inputs"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: inputsGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "Default",       code: "AppInput {\n    placeholderText: \"Type here…\"\n}",              placeholder: "Type here…", valid: true  },
                        { title: "Invalid",       code: "AppInput {\n    placeholderText: \"invalid\"\n    valid: false\n}", placeholder: "invalid",   valid: false },
                        { title: "Search input",  code: "SearchInput {\n    placeholderText: \"Search mods…\"\n}",         kind: "search" }
                    ]

                    delegate: ComponentsCard {
                        width: inputsGrid.computedCellWidth
                        height: inputsGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.kind === "search" ? searchComp : inputComp

                            Component {
                                id: inputComp
                                AppInput {
                                    width: 200
                                    placeholderText: modelData.placeholder
                                    valid: modelData.valid
                                }
                            }
                            Component {
                                id: searchComp
                                SearchInput {
                                    width: 200
                                    placeholderText: "Search mods…"
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // AppNumberInput + AppTextSelect
            // ============================================================
            AppGrid {
                id: numberGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "AppNumberInput", code: "AppNumberInput {\n    minimum: 0\n    maximum: 100\n    text: \"42\"\n}" },
                        { title: "AppTextSelect",  code: "AppTextSelect {\n    model: [\"1.20.1\", \"1.21.1\"]\n    placeholderText: \"version\"\n}" }
                    ]

                    delegate: ComponentsCard {
                        width: numberGrid.computedCellWidth
                        height: numberGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.title === "AppNumberInput" ? numberComp : textSelectComp

                            Component {
                                id: numberComp
                                AppNumberInput {
                                    width: 200
                                    minimum: 0
                                    maximum: 100
                                    text: "42"
                                }
                            }
                            Component {
                                id: textSelectComp
                                AppTextSelect {
                                    width: 200
                                    model: ["1.20.1", "1.21.1", "1.21.4"]
                                    placeholderText: "version"
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // AppCheckbox
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Checkboxes"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: checkboxesGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "Unchecked", code: "AppCheckbox {\n}", checked: false },
                        { title: "Checked",   code: "AppCheckbox {\n    checked: true\n}", checked: true }
                    ]

                    delegate: ComponentsCard {
                        width: checkboxesGrid.computedCellWidth
                        height: checkboxesGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppCheckbox {
                            checked: modelData.checked
                            onToggled: checked = !checked
                        }
                    }
                }
            }

            // ============================================================
            // AppSelect
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Selects"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: selectGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "With icons",    code: "AppSelect {\n    model: [\n        { name: \"Vanilla\", icon: \"vanilla\" },\n        { name: \"Fabric\", icon: \"fabric\" }\n    ]\n}", withIcons: true },
                        { title: "Without icons", code: "AppSelect {\n    model: [\"Solo\", \"Multiplayer\"]\n}", withIcons: false }
                    ]

                    delegate: ComponentsCard {
                        width: selectGrid.computedCellWidth
                        height: selectGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppSelect {
                            width: 200
                            model: modelData.withIcons
                                   ? [ { name: "Vanilla", icon: "vanilla" },
                                       { name: "Fabric",  icon: "fabric"  },
                                       { name: "Forge",   icon: "forge"   } ]
                                   : [ "Solo", "Multiplayer" ]
                            currentIndex: 0
                        }
                    }
                }
            }

            // ============================================================
            // AppSlider + AppRangeSlider + SliderWrap
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Sliders"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: slidersGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "AppSlider",      code: "AppSlider {\n    from: 0\n    to: 100\n    value: 50\n}", kind: "slider" },
                        { title: "AppRangeSlider", code: "AppRangeSlider {\n    from: 0\n    to: 100\n    first.value: 20\n    second.value: 80\n}", kind: "range" },
                        { title: "SliderWrap",     code: "SliderWrap {\n    from: 0\n    to: 100\n    value: 50\n}", kind: "wrap" }
                    ]

                    delegate: ComponentsCard {
                        width: slidersGrid.computedCellWidth
                        height: slidersGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.kind === "slider" ? sliderComp
                                           : modelData.kind === "range"  ? rangeComp
                                           :                               wrapComp

                            Component {
                                id: sliderComp
                                AppSlider {
                                    width: 200
                                    from: 0
                                    to: 100
                                    stepSize: 1
                                    value: 50
                                }
                            }
                            Component {
                                id: rangeComp
                                AppRangeSlider {
                                    width: 200
                                    from: 0
                                    to: 100
                                    stepSize: 1
                                    first.value: 20
                                    second.value: 80
                                }
                            }
                            Component {
                                id: wrapComp
                                SliderWrap {
                                    width: 200
                                    from: 0
                                    to: 100
                                    stepSize: 1
                                    value: 50
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // AppIcon
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Icons"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: iconGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "White",   code: "AppIcon {\n    source: \"../assets/icons/play.svg\"\n    color: Theme.coreWhite\n}",    color: Theme.coreWhite },
                        { title: "Green",   code: "AppIcon {\n    source: \"../assets/icons/play.svg\"\n    color: Theme.coreGreen2\n}",   color: Theme.coreGreen2 },
                        { title: "Warning", code: "AppIcon {\n    source: \"../assets/icons/play.svg\"\n    color: Theme.coreWarning2\n}", color: Theme.coreWarning2 }
                    ]

                    delegate: ComponentsCard {
                        width: iconGrid.computedCellWidth
                        height: iconGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppIcon {
                            source: "../assets/icons/play.svg"
                            size: 32
                            smooth: true
                            color: modelData.color
                        }
                    }
                }
            }

            // ============================================================
            // AppSmallLink + AppScrollBar
            // ============================================================
            AppGrid {
                id: linkGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "AppSmallLink", code: "AppSmallLink {\n    href: \"https://example.com\"\n}", kind: "link" },
                        { title: "AppScrollBar", code: "AppScrollBar {\n    position: 0.2\n    size: 0.5\n}", kind: "scrollbar" }
                    ]

                    delegate: ComponentsCard {
                        width: linkGrid.computedCellWidth
                        height: linkGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.kind === "link" ? linkComp : scrollbarComp

                            Component {
                                id: linkComp
                                AppSmallLink {
                                    href: "https://example.com"
                                }
                            }
                            Component {
                                id: scrollbarComp
                                AppScrollBar {
                                    width: 8
                                    height: 120
                                    position: 0.2
                                    size: 0.5
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // AppDisclosure
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Disclosure"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: disclosureGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "Collapsed", code: "AppDisclosure {\n    title: \"Filters\"\n    expanded: false\n}", expanded: false },
                        { title: "Expanded",  code: "AppDisclosure {\n    title: \"Filters\"\n    expanded: true\n}",  expanded: true  }
                    ]

                    delegate: ComponentsCard {
                        width: disclosureGrid.computedCellWidth
                        height: disclosureGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppDisclosure {
                            width: 200
                            title: "Filters"
                            expanded: modelData.expanded

                            Text {
                                text: "Advanced options go here"
                                color: Theme.coreGrey1
                            }
                        }
                    }
                }
            }

            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Modding components"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: modGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "ModdingAppDisclosure + SelectionList",
                          code: "ModdingAppDisclosure {\n    title: \"Category\"\n    expanded: true\n    isClearable: true\n    count: 2\n    ModdingSelectionList { ... }\n}",
                          kind: "disclosure" },
                        { title: "ModdingSelectionList (none selected)",
                          code: "ModdingSelectionList {\n    options: [...]\n    selectedKeys: []\n}",
                          kind: "list" }
                    ]

                    delegate: ComponentsCard {
                        width: modGrid.computedCellWidth
                        height: modGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.kind === "disclosure" ? modDiscComp : modListComp

                            Component {
                                id: modDiscComp
                                ModdingAppDisclosure {
                                    width: 200
                                    title: "Category"
                                    expanded: true
                                    isClearable: true
                                    count: 2

                                    ModdingSelectionList {
                                        Layout.fillWidth: true
                                        options: [
                                            { key: "mods", label: "Mods" },
                                            { key: "modpacks", label: "Modpacks" },
                                            { key: "shaders", label: "Shaders" }
                                        ]
                                        selectedKeys: ["mods", "shaders"]
                                    }
                                }
                            }
                            Component {
                                id: modListComp
                                ModdingSelectionList {
                                    width: 200
                                    options: [
                                        { key: "mods", label: "Mods" },
                                        { key: "modpacks", label: "Modpacks" },
                                        { key: "shaders", label: "Shaders" },
                                        { key: "textures", label: "Textures" }
                                    ]
                                    selectedKeys: []
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // AppLoopVideo
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Loop video"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            AppGrid {
                id: videoGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "Hero video",
                          code: "AppLoopVideo {\n    muted: true\n    source: \"../assets/news_hero.mp4\"\n    fillMode: \"crop\"\n}" }
                    ]

                    delegate: ComponentsCard {
                        width: videoGrid.computedCellWidth
                        height: videoGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        AppLoopVideo {
                            width:200
                            height:150
                            muted: true
                            source: "../assets/news_hero.mp4"
                            fillMode: "crop"
                        }
                    }
                }
            }

            // ============================================================
            // NewsCard + ModCard + NavButton + ModdingNavButton
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Cards & nav"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 16

                // ---- NewsCard ----
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Text {
                        text: "NewsCard"
                        font.pixelSize: 18
                        font.bold: true
                        color: Theme.coreWhite
                    }

                    NewsCard {
                        Layout.preferredWidth: 300
                        Layout.preferredHeight: 400
                        imageLink: "../external/officialnewsimage1.jpg"
                        title: "Article title"
                        comment: "Short description of the article"
                        date: "2 h ago"
                    }

                    Text {
                        Layout.fillWidth: true
                        text: "NewsCard {\n    title: \"Article title\"\n    comment: \"Short description\"\n    date: \"2 h ago\"\n    imageLink: \"../external/officialnewsimage1.jpg\"\n}"
                        font.pixelSize: 13
                        color: Theme.coreGrey2
                        font.family: "monospace"
                        wrapMode: Text.Wrap
                    }
                }

                // ---- ModCard ----
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Text {
                        text: "ModCard"
                        font.pixelSize: 18
                        font.bold: true
                        color: Theme.coreWhite
                    }

                    ModCard {
                        Layout.preferredWidth: 400
                        mod: {
                            "name": "Sodium",
                            "author": "CaffeineMC",
                            "description": "Rendering engine optimization",
                            "downloads": 12000000,
                            "iconUrl": "../external/officialnewsimage1.jpg"
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: "ModCard {\n    mod: {\n        name: \"Sodium\",\n        author: \"CaffeineMC\",\n        description: \"Rendering engine optimization\",\n        downloads: 12000000\n        iconUrl: ../external/officialnewsimage1.jpg\n    }\n}"
                        font.pixelSize: 13
                        color: Theme.coreGrey2
                        font.family: "monospace"
                        wrapMode: Text.Wrap
                    }
                }
            }


            AppGrid {
                id: navGrid
                Layout.fillWidth: true
                scrollable: false
                minCellWidth: 250
                maxCellWidth: 350
                cellHeight: 300
                gap: 24
                outerMargin: 32
                centerContent: true

                Repeater {
                    model: [
                        { title: "NavButton (inactive)",  code: "NavButton {\n    text: \"News\"\n    active: false\n}",  kind: "nav" },
                        { title: "NavButton (active)",    code: "NavButton {\n    text: \"News\"\n    active: true\n}",   kind: "nav" },
                        { title: "ModdingNavButton",      code: "ModdingNavButton {\n    text: \"Modrinth\"\n    iconName: \"modrinth\"\n    active: true\n}", kind: "modnav" }
                    ]

                    delegate: ComponentsCard {
                        width: navGrid.computedCellWidth
                        height: navGrid.cellHeight
                        title: modelData.title
                        code: modelData.code

                        Loader {
                            sourceComponent: modelData.kind === "modnav" ? modNavComp : navComp

                            Component {
                                id: navComp
                                NavButton {
                                    height: 40
                                    width: 200
                                    text: "News"
                                    active: modelData.title.indexOf("active") !== -1 && modelData.title.indexOf("inactive") === -1
                                }
                            }
                            Component {
                                id: modNavComp
                                ModdingNavButton {
                                    height:40
                                    width: 200
                                    text: "Modrinth"
                                    iconName: "modrinth"
                                    active: true
                                }
                            }
                        }
                    }
                }
            }

            // ============================================================
            // Page structure components
            // ============================================================
            Item {
                height: 44
                Layout.fillWidth: true
                Text {
                    anchors.centerIn: parent
                    text: "Page structure components"
                    font.family: minecraftTenV2.name
                    font.pixelSize: 24
                    color: Theme.coreWhite
                }
            }

            Item {
                Layout.fillWidth: true
                Layout.preferredHeight: 120
                Text {
                    anchors.centerIn: parent
                    width: parent.width - 40
                    horizontalAlignment: Text.AlignHCenter
                    text: "AppScrollable, AppScrollBar, AppGrid, FilterAside, " +
                          "SearchInput, SliderWrap, ComponentsCard and AppLoopVideo " +
                          "are page structure components: they wrap and lay out the " +
                          "other components rather than being displayed alone."
                    color: Theme.coreGrey2
                    font.pixelSize: 14
                    wrapMode: Text.WordWrap
                    font.italic: true
                }
            }

            Item {
                Layout.fillWidth: true
                height: 100
            }
        }
    }
}