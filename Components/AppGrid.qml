import QtQuick
import QtQuick.Controls

Item {
    id: root

    property real minCellWidth: 280
    property real maxCellWidth: 348
    property real cellHeight: 318
    property real gap: 24
    property int  outerMargin: 32
    property bool centerContent: true
    property bool centerVertically: false
    property bool scrollable: true

    default property alias content: grid.data

    readonly property real _availWidth: Math.max(0, width - 2 * outerMargin)

    readonly property int computedColumns: {
        if (_availWidth < minCellWidth) return 1
        return Math.max(1, Math.floor((_availWidth + gap) / (minCellWidth + gap)))
    }

    readonly property real computedCellWidth: {
        var c = computedColumns
        var w = (_availWidth - gap * (c - 1)) / c
        return Math.max(minCellWidth, Math.min(maxCellWidth, w))
    }

    readonly property real blockWidth: {
        var c = computedColumns
        return Math.min(_availWidth, c * computedCellWidth + gap * (c - 1))
    }

    implicitHeight: grid.implicitHeight + 2 * outerMargin

    Flickable {
        id: flick
        anchors.fill: parent
        clip: true
        interactive: root.scrollable
        contentWidth: width
        contentHeight: Math.max(gridWrapper.height + 2 * root.outerMargin, height)
        boundsBehavior: Flickable.StopAtBounds

        ScrollBar.vertical: ScrollBar {
            policy: root.scrollable ? ScrollBar.AsNeeded : ScrollBar.AlwaysOff
        }

        Item {
            id: gridWrapper
            width: flick.width - 2 * root.outerMargin
            x: root.outerMargin
            y: {
                if (root.centerVertically
                    && grid.implicitHeight + 2 * root.outerMargin < flick.height)
                    return (flick.height - grid.implicitHeight) / 2
                return root.outerMargin
            }
            height: grid.implicitHeight

            Grid {
                id: grid
                width: root.blockWidth
                x: root.centerContent
                   ? Math.max(0, (gridWrapper.width - width) / 2)
                   : 0
                columns: root.computedColumns
                columnSpacing: root.gap
                rowSpacing: root.gap
            }
        }
    }
}