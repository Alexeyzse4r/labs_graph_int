
import QtQuick 2.0
import QtQuick.Window 2.3

import "."

Window {
    id: root
    visible: true
    width: 1000
    height: 680
    title: canvas.saveFailed ? "Ошибка сохранения canvas.png" : "Рисование"
    onClosing: _backend.save()


    Rectangle {
        id: tools
        width: parent.width
        height: 150
        color: "#545454"

        property color paintColor: "#33B5E5"
        property int thickness: 1
        property int spacing: 4

        Column {
            spacing: tools.spacing
            anchors.centerIn: parent

            Row {
                spacing: tools.spacing
                anchors.horizontalCenter: parent.horizontalCenter

                Repeater {
                    model: ["#33B5E5", "#99CC00", "#FFBB33", "#FF4444"]
                    Square {
                        active: tools.paintColor === color
                        color: modelData
                        onClicked: tools.paintColor = color
                    }
                }
            }

            Row {
                spacing: tools.spacing
                anchors.horizontalCenter: parent.horizontalCenter

                Repeater {
                    model: [1,2,3,4,5]

                    Circle {
                        id: circle
                        active: tools.thickness === thickness
                        thickness: modelData
                        text: thickness
                        onClicked: tools.thickness = thickness
                    }
                }
            }
        }

    }

    Canvas {
        id: canvas
        objectName: "canvas"
        property bool modified: false
        property bool saveFailed: false
        anchors {
            left: parent.left
            right: parent.right
            top: tools.bottom
            bottom: parent.bottom
            margins: 8
        }

        property real lastX
        property real lastY

        MouseArea {
            anchors.fill: parent
            onPressed: {
                canvas.lastX = mouseX
                canvas.lastY = mouseY
                var ctx = canvas.getContext("2d")
                ctx.fillStyle = tools.paintColor
                ctx.beginPath()
                ctx.arc(mouseX, mouseY, tools.thickness / 2, 0, 2 * Math.PI)
                ctx.fill()
                canvas.requestPaint()
                canvas.modified = true
            }
            onPositionChanged: {
                if (!pressed) return
                var ctx = canvas.getContext("2d")
                ctx.strokeStyle = tools.paintColor
                ctx.lineWidth = tools.thickness
                ctx.lineCap = "round"
                ctx.beginPath()
                ctx.moveTo(canvas.lastX, canvas.lastY)
                ctx.lineTo(mouseX, mouseY)
                ctx.stroke()
                canvas.lastX = mouseX
                canvas.lastY = mouseY
                canvas.requestPaint()
                canvas.modified = true
            }
        }
    }
}
