import QtQuick
Rectangle {
    property string status: ""
    implicitWidth: caption.implicitWidth + 18; implicitHeight: 26; radius: 5
    color: status === "На ремонте" ? "#f9ded8" : status === "В эксплуатации" ? "#deeadf" : "#e4e9ef"
    Text { id: caption; anchors.centerIn: parent; text: parent.status; color: "#26332c"; font.pixelSize: 12 }
}
