var mojopro2 = window.location.protocol;
if (mojopro2 == "https:") {
mojosrc = "https://secure.img-cdn.mediaplex.com/0/documentwrite.js";
}
else
  {
mojosrc = "http://img-cdn.mediaplex.com/0/documentwrite.js";
  };
var jssrc = '<scr' + 'ipt type="text/javascript" src="' + mojosrc + '"></scr' + 'ipt>';
if( window.DocumentWrite ){
    DocumentWrite( jssrc );
}
  else {
    document.write( jssrc );
};
//-->
 
(function(){
var mojopro = window.location.protocol;
if (mojopro == "https:") {
mojopro = "https://secure.img-cdn.mediaplex.com/0/";
}
else  {
mojopro = "http://img-cdn.mediaplex.com/0/";
  };  
var mpvce = '<mpvce/>';
if (mpvce == 1) {
mpvclick = encodeURIComponent("http://www4.smartadserver.com/clic/countgo.asp?1293347;160927;4730199566738159474;[8081935];V;systemtarget=$a=0t;$cn=US_;$isp=0;$qc=1309165005;$ql=high;$qpc=ct19;$qpp=0;$qt=78_1522_38205t;$b=11090;$o=11061;$c=34;;target=[http:;4740623;URL=");
mpvc = mpvclick;
}
else if (mpvce == 2) {
mpvclick2 = encodeURIComponent("http://www4.smartadserver.com/clic/countgo.asp?1293347;160927;4730199566738159474;[8081935];V;systemtarget=$a=0t;$cn=US_;$isp=0;$qc=1309165005;$ql=high;$qpc=ct19;$qpp=0;$qt=78_1522_38205t;$b=11090;$o=11061;$c=34;;target=[http:;4740623;URL=");
mpvc = encodeURIComponent(mpvclick2);
}
else
  {
mpvc = ("http://www4.smartadserver.com/clic/countgo.asp?1293347;160927;4730199566738159474;[8081935];V;systemtarget=%24a%3D0t%3B%24cn%3DUS_%3B%24isp%3D0%3B%24qc%3D1309165005%3B%24ql%3Dhigh%3B%24qpc%3Dct19%3B%24qpp%3D0%3B%24qt%3D78_1522_38205t%3B%24b%3D11090%3B%24o%3D11061%3B%24c%3D34%3B;target=%5Bhttp%3A;4740623;URL=");
  }; 
var mpcke = '<mpcke/>';
if (mpcke == 1) {
mpcclick = encodeURIComponent("altfarm.mediaplex.com%2Fad%2Fck%2F19193-137874-10144-0%3Fmpt%3D%5B8081935%5D");
mpck = "http://" + mpcclick;
}
else if (mpcke == 2) {
mpcclick2 = encodeURIComponent("altfarm.mediaplex.com%2Fad%2Fck%2F19193-137874-10144-0%3Fmpt%3D%5B8081935%5D");
mpck = "http://" + encodeURIComponent(mpcclick2);
}
else
  {
mpck = ("http://altfarm.mediaplex.com%2Fad%2Fck%2F19193-137874-10144-0%3Fmpt%3D%5B8081935%5D");
  };
var mp_swver = 0, mp_html = "";
if( navigator.mimeTypes && navigator.mimeTypes["application/x-shockwave-flash"] && navigator.mimeTypes["application/x-shockwave-flash"].enabledPlugin ) {
  if( navigator.plugins && navigator.plugins["Shockwave Flash"] ) {
    mp_swver = (navigator.plugins["Shockwave Flash"].description.split( " " ))[2];
  }
} else if ( navigator.userAgent && navigator.userAgent.indexOf("MSIE") >= 0 && ( navigator.userAgent.indexOf("Windows") >= 0 ) ) {
var mp_axo,e;
  for( var mp_i = 11; mp_i > 6; mp_i-- ) {
    try {
    mp_axo = new ActiveXObject("ShockwaveFlash.ShockwaveFlash." + mp_i );
    mp_swver = mp_i;
    break;
    } catch (e) {}
  }
}
if( mp_swver >= 6 ) {
  mp_html =  '<object classid="clsid:D27CDB6E-AE6D-11cf-96B8-444553540000" ';
  mp_html += ' codebase="https://download.macromedia.com/pub/shockwave/cabs/flash/swflash.cab#version=6,0,40,0" id="8552210" name="movie8552210" width="300" height="250">';
  if( mp_swver > 5 ) {
    mp_html += '<param name="FlashVars" value="clickTAG=' + mpvc + mpck +'&clickTag=' + mpvc + mpck + '&clickTag1=' + mpvc + mpck + '">';
    mp_html += '<param name="movie" value="' + mojopro + '19193/137874/mcl_300x250_2.swf">';
    mp_html += '<param name="wmode" value="opaque">';
    mp_html += '<param name="allowscriptaccess" value="always">';
  } 
  else {
    mp_html += '<param name="movie" value="' + mojopro + '19193/137874/mcl_300x250_2.swf?clickTAG=' + mpvc + mpck +'&clickTag=' + mpvc + mpck + '&clickTag1=' + mpvc + mpck + '">';
  	mp_html += '<param name="wmode" value="opaque">';
  	mp_html += '<param name="allowscriptaccess" value="always">';
  }
  if( mp_swver > 5 ) {
    mp_html += '<embed wmode="opaque" allowscriptaccess="always" name="19193/137874/mcl_300x250_2." src="' + mojopro + '19193/137874/mcl_300x250_2.swf" FlashVars="clickTAG=' + mpvc + mpck  +'&clickTag=' + mpvc + mpck  +'&clickTag1=' + mpvc + mpck  + '"';
	}
  else {
    mp_html += '<embed wmode="opaque" allowscriptaccess="always" NAME="19193/137874/mcl_300x250_2." src="' + mojopro + '19193/137874/mcl_300x250_2.swf?clickTAG=' + mpvc + mpck  +'&clickTag=' + mpvc + mpck  +'&clickTag1=' + mpvc + mpck  + '"';
	}
  mp_html += ' swLiveConnect="false" width="300" height="250" type="application/x-shockwave-flash" pluginspage="">';
  mp_html += '</embed>';
  mp_html += '</object>';
  if( window.DocumentWrite )
    DocumentWrite( mp_html );
  else
    document.write( mp_html );
} else if( !( navigator.appName && navigator.appName.indexOf("Netscape") >= 0 && navigator.appVersion.indexOf("2.") >= 0 ) ) {
  document.write('<a href="http://www4.smartadserver.com/clic/countgo.asp?1293347;160927;4730199566738159474;[8081935];V;systemtarget=$a=0t;$cn=US_;$isp=0;$qc=1309165005;$ql=high;$qpc=ct19;$qpp=0;$qt=78_1522_38205t;$b=11090;$o=11061;$c=34;;target=[http:;4740623;URL=http://altfarm.mediaplex.com/ad/ck/19193-137874-10144-0?mpt=[8081935]" target="_blank"><img src="http://img-cdn.mediaplex.com/0/19193/137874/mcl_300x250_2.jpg" width="300" height="250" border="0" alt=""></a>');
}
})();
//-->

