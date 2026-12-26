import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Effects
import Qt5Compat.GraphicalEffects
import Components
import Theme

Rectangle {
    id: page
    color: Theme.coreOffBlack
    focus: true

    readonly property string heroSource: {
        var heroes = [
            "../assets/news_hero.mp4",
            "../assets/news_hero2.mp4"
        ]
        return heroes[Math.floor(Math.random() * heroes.length)]
    }

    readonly property var newsItems: {
        if (!official_news || !official_news.news)
            return []
        var v = official_news.news
        if (v.result && v.result.results)
            return v.result.results
        if (Array.isArray(v))
            return v
        return []
    }

    function relativeDate(timestamp) {
        if (!timestamp) return ""
        var then = new Date(timestamp * 1000)
        var now = new Date()
        var diff = Math.floor((now - then) / 1000)
        if (diff < 0)          return "just now"
        if (diff < 60)         return "just now"
        if (diff < 3600)       return Math.floor(diff / 60) + " min ago"
        if (diff < 86400)      return Math.floor(diff / 3600) + " h ago"
        if (diff < 7 * 86400)  return Math.floor(diff / 86400) + " day ago"
        return Qt.formatDateTime(then, "dd MMM yyyy")
    }

    AppScrollable {
        anchors.fill: parent

        Item {
            width: parent.width
            height: page.height * page.width / 2000

            AppLoopVideo {
                anchors.fill: parent
                muted: true
                source: page.heroSource
                fillMode: "crop"
            }

            Rectangle {
                anchors.fill: parent
                gradient: Gradient {
                    GradientStop { position: 0.0; color: "transparent" }
                    GradientStop { position: 1.0; color: Theme.coreOffBlack }
                }
            }

            Text {
                anchors.fill: parent
                text: "Deep Freeze"
                font.family: minecraftTenV2.name
                font.pixelSize: 48
                color: Theme.coreWhite
                verticalAlignment: Text.AlignVCenter
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                anchors.fill: parent
                anchors.bottomMargin: parent.height * 0.25
                text: "And other news"
                font.family: minecraftTenV2.name
                font.pixelSize: 28
                color: Theme.coreWhite
                verticalAlignment: Text.AlignBottom
                horizontalAlignment: Text.AlignHCenter
            }
        }

        AppGrid {
            id: newsGrid
            width: parent.width
            scrollable: false
            minCellWidth: 350
            maxCellWidth: 450
            cellHeight: 400
            gap: 24
            outerMargin: 32
            centerContent: true

            Repeater {
                model: page.newsItems

                delegate: NewsCard {
                    width:  newsGrid.computedCellWidth
                    height: newsGrid.cellHeight

                    title:     modelData && modelData.title       !== undefined ? modelData.title       : ""
                    comment:   modelData && modelData.description !== undefined ? modelData.description : ""
                    imageLink: modelData && modelData.image       !== undefined ? modelData.image       : ""
                    link:      modelData && modelData.url         !== undefined ? modelData.url         : ""
                    date:      modelData && modelData.time
                               ? page.relativeDate(modelData.time)
                               : ""
                }
            }
        }

        Item {
            width: parent.width
            height: 100

            Rectangle {
                anchors.top: parent.top
                anchors.horizontalCenter: parent.horizontalCenter
                width: parent.width - 64
                height: 1
                color: Qt.rgba(1, 1, 1, 0.1)
            }

            Row {
                id: seeAllRow
                anchors.centerIn: parent
                spacing: 10

                Text {
                    text: "See All News"
                    font.pixelSize: 18
                    color: seeAllMouse.containsMouse ? Theme.coreWhite : Theme.vanillaGreen5
                    anchors.verticalCenter: parent.verticalCenter
                    font.underline: seeAllMouse.containsMouse
                }

                AppIcon {
                    source: "../assets/icons/chevron-right.svg"
                    size: 14
                    anchors.verticalCenter: parent.verticalCenter
                    color: seeAllMouse.containsMouse ? Theme.coreWhite : Theme.vanillaGreen5 
                }
            }

            MouseArea {
                id: seeAllMouse
                anchors.fill: seeAllRow
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: Qt.openUrlExternally("https://www.minecraft.net/en-us/article")
            }
        }
        
        Item {
            width: parent.width
            height: 32
        }
    }

    Text {
        anchors.centerIn: parent
        visible: page.newsItems.length === 0
        text: official_news && official_news.news
              ? ""
              : "Loading…"
        color: Theme.coreWhite
        font.pixelSize: 16
        z: 10
    }
}