import QtQuick
import QtQuick.Controls
ApplicationWindow {
    visible: true; width: 650; height: 250; title: "Ошибка запуска"
    Label { anchors.fill: parent; anchors.margins: 24; wrapMode: Text.Wrap; text: startupError.message }
}
