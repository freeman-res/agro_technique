import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
Rectangle {
    id: card
    property string heading: ""
    property string value: ""
    Layout.fillWidth: true; implicitHeight: 105; radius: 6; color: "white"; border.color: "#d9e2dc"
    ColumnLayout {
        anchors.fill: parent; anchors.margins: 14
        Label { text: card.heading; Layout.fillWidth: true; wrapMode: Text.Wrap; color: "#405449" }
        Label { text: card.value; font.pixelSize: 27; font.bold: true; color: "#234d37" }
    }
}
