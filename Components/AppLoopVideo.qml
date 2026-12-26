import QtQuick
import QtMultimedia

Item {
    id: root

    property url source
    property bool muted: true
    property string fillMode: "crop"
    readonly property bool playing: player.playbackState === MediaPlayer.PlayingState

    onSourceChanged: {
        if (source !== "") {
            player.source = source
            player.play()
        } else {
            player.stop()
            player.source = ""
        }
    }

    Component.onDestruction: player.stop()

    MediaPlayer {
        id: player
        loops: MediaPlayer.Infinite
        videoOutput: videoOutput
        audioOutput: AudioOutput { muted: root.muted }

        onMediaStatusChanged: {
            if ((mediaStatus === MediaPlayer.LoadedMedia
                 || mediaStatus === MediaPlayer.BufferedMedia)
                && playbackState === MediaPlayer.StoppedState) {
                play()
            }
        }
    }

    VideoOutput {
        id: videoOutput
        anchors.fill: parent
        fillMode: root.fillMode === "fit"     ? VideoOutput.PreserveAspectFit
                : root.fillMode === "stretch" ? VideoOutput.Stretch
                :                               VideoOutput.PreserveAspectCrop
    }
}