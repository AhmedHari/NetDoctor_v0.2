"use strict";
const $ = id => document.getElementById(id);
const en = {};
document.querySelectorAll("[data-i18n]").forEach(el => { en[el.dataset.i18n] = el.textContent; });
const ar = {
  subtitle:"تشخيص الشبكات الذكي", eyebrow:"افهم شبكتك", headline:"حدد الخطوة التالية بسرعة.", intro:"افحص اتصالك واحتفظ بسجل خاص على هذا الجهاز.", run:"بدء التشخيص ←", ready:"جاهز. لا تُجرى الاختبارات تلقائياً.",
  connectivity:"اتصال TCP", latency:"متوسط زمن الاستجابة", loss:"فقدان الحزم", dns:"حل DNS", icmp:"أربع حزم ICMP إلى 1.1.1.1", assessment:"التقييم", next:"الخطوات المقترحة", rules:"قواعد", noresult:"ابدأ التشخيص لعرض القياسات والاقتراحات.", details:"تفاصيل الاتصال المحلي (خاصة)",
  historytag:"على هذا الجهاز", history:"السجل الأخير", download:"تنزيل JSON ↓", historyhelp:"تُعرض آخر 50 نتيجة. تُحذف معرّفات الشبكة المحلية والأخطاء الخام من التقارير.", empty:"لا توجد نتائج محفوظة.", tool:"أداة اختيارية", porttitle:"اختبار منفذ TCP واحد", porthelp:"اختبر فقط جهازاً تملكه أو لديك إذن لاختباره.", host:"اسم الجهاز أو IP", port:"المنفذ", permission:"لدي إذن لاختبار هذا الجهاز.", testport:"اختبار المنفذ",
  privacy:"الخصوصية أولاً", neighbors:"الأجهزة المحلية", neighborhelp:"عرض ذاكرة ARP الحالية فقط. لا يتم مسح الشبكة؛ قد تكون القائمة ناقصة أو قديمة.", show:"عرض الذاكرة", footer:"لوحة محلية فقط · الاختبارات أدلة وليست إثباتاً للسبب. راجع التقارير قبل مشاركتها."
};
Object.assign(ar,{pdf:"تنزيل PDF ↓",trends:"اتجاهات الاتصال",interval:"الفاصل الزمني (ثوانٍ)",start:"بدء المراقبة",stop:"إيقاف المراقبة",variation:"تباين زمن الاستجابة (الانحراف المعياري)",monitorhelp:"تعمل المراقبة أثناء فتح هذه الصفحة فقط وبعد طلبك. فشل الاختبار لا يثبت انقطاع الإنترنت.",settings:"الخصوصية والسجل",private:"إخفاء وحذف معرّفات الشبكة المحلية من السجل",retention:"مدة الاحتفاظ (أيام)",save:"حفظ الإعدادات",clear:"حذف السجل"});
const arabicTips={
"No IPv4 default route or address detected. Check Wi-Fi or Ethernet and DHCP.":"لم يُكتشف مسار أو عنوان IPv4 افتراضي. تحقق من Wi-Fi أو Ethernet وDHCP.",
"Gateway did not answer ICMP. Check the local link; the router may block ping.":"لم تستجب البوابة لاختبار ICMP. تحقق من الاتصال المحلي؛ قد يحظر الموجه الاختبار.",
"DNS failed while the TCP probe succeeded. Check DNS configuration or resolver availability.":"فشل DNS بينما نجح TCP. تحقق من إعدادات DNS وتوفر محلل الأسماء.",
"The TCP probe failed. Check the connection, firewall or upstream service; one endpoint cannot prove an internet outage.":"فشل اختبار TCP. تحقق من الاتصال والجدار الناري والخدمة الخارجية؛ لا يكفي هدف واحد لإثبات الانقطاع.",
"ICMP replies were lost. Repeat the test; filtering or congestion may affect ping.":"فُقدت ردود ICMP. أعد الاختبار؛ قد يؤثر التصفية أو الازدحام في النتيجة.",
"Latency is elevated to this endpoint. Repeat on Ethernet and compare times.":"زمن الاستجابة إلى هذا الهدف مرتفع. أعد الاختبار باستخدام Ethernet وقارن النتائج.",
"ICMP measurement unavailable. Check whether ping is installed and permitted.":"قياس ICMP غير متاح. تحقق من تثبيت ping والسماح بتشغيله.",
"DNS and TCP probes failed. Compare with another device or connection before assigning a cause.":"فشل DNS وTCP. قارن بجهاز أو اتصال آخر قبل تحديد السبب.",
"No obvious issue in these probes. Repeat during a problem and compare history.":"لم تظهر مشكلة واضحة في الاختبارات. أعدها أثناء المشكلة وقارن بالسجل."
};
let lang = "en", selected = null, runs = [];
const tr = (english, arabic) => lang === "ar" ? arabic : english;
function translate() {
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-i18n]").forEach(el => { const k = el.dataset.i18n; el.textContent = lang === "ar" ? (ar[k] || en[k]) : en[k]; });
  $("language").textContent = lang === "ar" ? "English" : "العربية";
  if (selected) render(selected);
  drawHistory();
  monitorLabels();
}
$("language").addEventListener("click", () => { lang = lang === "en" ? "ar" : "en"; translate(); });
async function api(path, options={}) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error("HTTP " + response.status);
  return response.json();
}
const post = (path, body) => api(path, {method:"POST", headers:{"X-NetDoctor":"1", "Content-Type":"application/json"}, body:JSON.stringify(body || {})});
function render(item) {
  selected = item;
  const r = item.result, p = r.internet_ping;
  $("connectivity").textContent = r.tcp.status === "ok" ? tr("Reachable","يمكن الوصول") : tr("Failed","فشل");
  $("latency").textContent = p.avg_ms == null ? "—" : p.avg_ms + " ms";
  $("loss").textContent = p.loss_pct == null ? "—" : p.loss_pct + "%";
  $("dns").textContent = r.dns.status === "ok" ? (r.dns.ms + " ms") : r.dns.status==="timeout"?tr("Timed out","انتهت المهلة"):tr("Failed","فشل");
  $("variation").textContent=p.variation_ms==null?"—":p.variation_ms+" ms";
  $("tips").replaceChildren(...r.recommendations.map(t => { const li = document.createElement("li"); li.textContent = lang === "ar" ? (arabicTips[t]||t) : t; return li; }));
  $("details").textContent = JSON.stringify({route:r.route, gateway_ping:r.gateway_ping, internet_ping:r.internet_ping, dns:r.dns, tcp:r.tcp}, null, 2);
  $("report").href = "/api/report/" + item.id;
  $("report").classList.remove("hidden");
  $("pdf").href="/api/report/"+item.id+"/pdf"; $("pdf").classList.remove("hidden");
  $("message").removeAttribute("data-i18n");
  $("message").textContent = tr("Viewing run #","عرض النتيجة رقم ") + item.id + " · " + new Date(item.created).toLocaleString();
}
function drawHistory() {
  const box = $("history");
  box.replaceChildren();
  drawCharts();
  if (!runs.length) { const p = document.createElement("p"); p.textContent = tr("No saved runs yet.","لا توجد نتائج محفوظة."); box.append(p); return; }
  runs.forEach(item => {
    const row = document.createElement("div"), button = document.createElement("button"), value = document.createElement("span");
    row.className = "history-row"; button.type = "button"; button.textContent = "#" + item.id + " · " + new Date(item.created).toLocaleString();
    button.addEventListener("click", () => render(item));
    const n = item.result.internet_ping.avg_ms; value.textContent = n == null ? "—" : n + " ms";
    row.append(button, value); box.append(row);
  });
}
async function loadHistory() { runs = await api("/api/history"); drawHistory(); if (runs.length && !selected) render(runs[0]); }
async function runDiagnostic() {
  if ($("run").disabled) return;
  const button = $("run"); button.disabled = true;
  $("message").removeAttribute("data-i18n"); $("message").textContent = tr("Testing… this can take up to 30 seconds.","جارٍ الاختبار… قد يستغرق 30 ثانية.");
  try { const item = await post("/api/run"); render(item); await loadHistory();
    if(item.result.tcp.status!=="ok" || item.result.dns.status!=="ok") $("alert").textContent=tr("One or more probes failed. Review the findings.","فشل اختبار أو أكثر. راجع النتائج."); else $("alert").textContent=tr("TCP and DNS probes succeeded.","نجح اختبارا TCP وDNS."); }
  catch (err) { $("message").textContent = tr("Diagnostic failed: ","فشل التشخيص: ") + err.message; }
  finally { button.disabled = false; }
}
$("run").addEventListener("click", runDiagnostic);
$("portform").addEventListener("submit", async event => {
  event.preventDefault(); $("portresult").textContent = tr("Testing…","جارٍ الاختبار…");
  try { const r = await post("/api/tcp", {host:$("host").value.trim(), port:Number($("port").value), authorized:$("authorized").checked}); $("portresult").textContent = r.status === "ok" ? tr("Reachable in ","يمكن الوصول خلال ") + r.ms + " ms" : tr("Failed: ","فشل: ") + r.error; }
  catch (err) { $("portresult").textContent = tr("Request failed: ","فشل الطلب: ") + err.message; }
});
$("neighbors").addEventListener("click", async () => {
  try { const r = await post("/api/neighbors"); $("neighborresult").textContent = r.status === "ok" ? (r.entries.join("\n") || tr("Cache is empty.","الذاكرة فارغة.")) : tr("Unavailable.","غير متاح."); }
  catch (err) { $("neighborresult").textContent = err.message; }
});
let monitoring=false, timer=null, generation=0;
function monitorLabels(){
 $("monitorstate").textContent=monitoring?tr("Monitoring","مراقبة"):tr("Stopped","متوقف");
 $("start").disabled=monitoring; $("stop").disabled=!monitoring; $("interval").disabled=monitoring;
}
async function monitorTick(token){
 if(!monitoring || token!==generation) return;
 await runDiagnostic();
 if(monitoring && token===generation) timer=setTimeout(()=>monitorTick(token),Number($("interval").value)*1000);
}
$("start").onclick=()=>{if(!$("interval").reportValidity()||monitoring)return; monitoring=true; monitorLabels(); monitorTick(++generation);};
$("stop").onclick=()=>{monitoring=false;generation++;clearTimeout(timer);monitorLabels();};
function drawCharts(){
 const items=[...runs].reverse();
 for(const [id,key,unit,fixed] of [["latencychart","avg_ms","ms",0],["losschart","loss_pct","%",100]]){
  const canvas=$(id), w=Math.max(220,canvas.clientWidth), h=160;
  canvas.width=w*devicePixelRatio; canvas.height=h*devicePixelRatio;
  const ctx=canvas.getContext("2d");ctx.scale(devicePixelRatio,devicePixelRatio);
  const values=items.map(i=>i.result.internet_ping[key]);const valid=values.filter(n=>Number.isFinite(n));
  const max=fixed||Math.max(10,...valid)*1.1; const x=i=>42+i*(w-56)/Math.max(1,values.length-1);const y=n=>h-24-n/max*(h-44);
  ctx.font="11px sans-serif";ctx.fillStyle="#607681";ctx.strokeStyle="#dce7e8";
  for(const v of [0,max/2,max]){ctx.beginPath();ctx.moveTo(42,y(v));ctx.lineTo(w-12,y(v));ctx.stroke();ctx.fillText(Math.round(v)+unit,2,y(v)+4);}
  if(!valid.length){ctx.fillText(tr("No measurements","لا توجد قياسات"),55,70);continue;}
  ctx.strokeStyle="#087f76";ctx.lineWidth=2;ctx.beginPath();let previous=false;
  values.forEach((v,i)=>{if(!Number.isFinite(v)){previous=false;return;}if(previous)ctx.lineTo(x(i),y(v));else ctx.moveTo(x(i),y(v));previous=true;});ctx.stroke();
  ctx.fillStyle="#087f76";values.forEach((v,i)=>{if(Number.isFinite(v)){ctx.beginPath();ctx.arc(x(i),y(v),3,0,Math.PI*2);ctx.fill();}});
  ctx.fillStyle="#607681";ctx.fillText(tr("Oldest","الأقدم"),42,h-4);ctx.textAlign="right";ctx.fillText(tr("Newest","الأحدث"),w-12,h-4);
 }
 $("chartsummary").textContent=tr("Runs shown: ","عدد النتائج: ")+items.length+tr(" · Missing measurements leave gaps. Latest values are in history."," · القياسات المفقودة تظهر كفراغات. القيم الأخيرة في السجل.");
}
window.addEventListener("resize",drawCharts);
async function initSettings(){const s=await api("/api/settings");$("private").checked=s.private;$("retention").value=s.retention;}
$("settingsform").onsubmit=async e=>{e.preventDefault();try{await post("/api/settings",{private:$("private").checked,retention:Number($("retention").value)});selected=null;resetResult();await loadHistory();$("settingsstatus").textContent=tr("Saved. Private mode redacts existing history too.","تم الحفظ. تُحذف المعرّفات من السجل السابق أيضاً.");}catch(e){$("settingsstatus").textContent=e.message;}};
function resetResult(){selected=null;for(const id of ["connectivity","latency","loss","dns","details","variation"])$(id).textContent="—";$("tips").textContent=tr("Run diagnostics to see measured results and suggestions.","ابدأ التشخيص لعرض القياسات والاقتراحات.");for(const id of ["report","pdf"])$(id).classList.add("hidden");$("message").textContent=tr("Ready.","جاهز.");}
$("clear").onclick=async()=>{if(!confirm(tr("Delete all saved diagnostic history?","هل تريد حذف سجل التشخيص بالكامل؟")))return;try{await post("/api/history/clear");resetResult();await loadHistory();$("settingsstatus").textContent=tr("History deleted.","تم حذف السجل.");}catch(e){$("settingsstatus").textContent=e.message;}};
Promise.all([loadHistory(),initSettings()]).catch(err=>{$("message").textContent=tr("Could not load local data: ","تعذر تحميل البيانات: ")+err.message;});
monitorLabels();
