import QtQuick
import QtQuick.Effects

Item {
    id: root

    property url    source: ""
    property color  color:  "white"
    property int    size:   20

    implicitWidth:  size
    implicitHeight: size

    Image {
        id: img
        anchors.fill: parent
        source: root.source
        sourceSize: Qt.size(root.size * 2, root.size * 2)
        fillMode: Image.PreserveAspectFit
        smooth: false
        visible: false
    }

    MultiEffect {
        anchors.fill: parent
        source: img
        colorization: 1.0
        colorizationColor: root.color
        visible: root.source.toString() !== ""
    }
}