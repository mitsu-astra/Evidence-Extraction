$(document).ready(function() {
  var b = $("div#navbar > ul > li");
  $("div#navbar").find("div.drop").first().css("left", "4px");
  var a = null, c = -1, d = function() {
    a && a.hide()
  };
  b.mouseover(function() {
    var e = $(this).children("div.drop");
    c = window.setTimeout(function() {
      a && a.hide();
      a = e;
      e.show()
    }, 300)
  });
  b.mouseout(function() {
    window.clearTimeout(c)
  });
  $("div#bn").mouseover(function() {
    window.setTimeout(d, 300)
  });
  $("div#bc").mouseover(function() {
    window.setTimeout(d, 300)
  })
  HideInShare();
});
    
function HideInShare()
{
  var browser = navigator.appCodeName + navigator.appName;
  if (browser == "MozillaOpera")
  {
    $(".linkedCount").hide();
  }
}
