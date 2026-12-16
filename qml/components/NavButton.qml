import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
Button {
    id: control
    Layout.fillWidth: true
    property bool selected: false
    implicitHeight: 44
    contentItem: Text { text: control.text; color: control.selected ? "white" : "#24372d"; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; font.pixelSize: 15 }
    background: Rectangle { radius: 5; color: control.selected ? "#285a40" : control.hovered ? "#dce8df" : "#e9eeea" }
}
