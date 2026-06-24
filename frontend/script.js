async function predict(){

let stock = document.getElementById("stock").value

let response = await fetch(
"http://127.0.0.1:8000/predict?stock=" + stock
)

let data = await response.json()

let up = parseFloat(data.uptrend)
let down = parseFloat(data.downtrend)

document.getElementById("result").innerHTML = `
<h2>${data.final_prediction}</h2>

<div class="label">📈 Uptrend: ${data.uptrend}</div>
<div class="bar up" style="width:${up}%"></div>

<div class="label">📉 Downtrend: ${data.downtrend}</div>
<div class="bar down" style="width:${down}%"></div>
`
}