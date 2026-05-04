//https://www.w3schools.com/howto/howto_js_progressbar.asp
var i = 0;
function runProgress() {
  if (i == 0) {
    i = 1;
    var elem = document.getElementById("runBar");
    var width = 1;
    var id = setInterval(frame, 100);
    function frame() {
      if (width >= 100) {
        clearInterval(id);
        i = 0;
      } else {
        width++;
        elem.style.width = width + "%";
      }
    }
  }
}