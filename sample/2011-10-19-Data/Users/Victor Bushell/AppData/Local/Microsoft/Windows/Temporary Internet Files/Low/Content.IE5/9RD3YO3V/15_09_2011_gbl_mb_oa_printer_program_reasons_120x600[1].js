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
mpvclick = encodeURIComponent("http://ad.doubleclick.net/click;h=v8/3ba4/3/0/*/b;246574973;0-0;0;64649162;933-120/600;44158493/44176280/1;;~aopt=2/ff/ff/ff;~fdr=241990821;0-0;1;60670875;2321-160/600;42409879/42427666/1;;~aopt=2/1/ff/2;~sscs=?");
mpvc = mpvclick;
}
else if (mpvce == 2) {
mpvclick2 = encodeURIComponent("http://ad.doubleclick.net/click;h=v8/3ba4/3/0/*/b;246574973;0-0;0;64649162;933-120/600;44158493/44176280/1;;~aopt=2/ff/ff/ff;~fdr=241990821;0-0;1;60670875;2321-160/600;42409879/42427666/1;;~aopt=2/1/ff/2;~sscs=?");
mpvc = encodeURIComponent(mpvclick2);
}
else
  {
mpvc = ("http://ad.doubleclick.net/click%3Bh%3Dv8/3ba4/3/0/%2a/b%3B246574973%3B0-0%3B0%3B64649162%3B933-120/600%3B44158493/44176280/1%3B%3B%7Eaopt%3D2/ff/ff/ff%3B%7Efdr%3D241990821%3B0-0%3B1%3B60670875%3B2321-160/600%3B42409879/42427666/1%3B%3B%7Eaopt%3D2/1/ff/2%3B%7Esscs%3D%3f");
  }; 
var mpcke = '<mpcke/>';
if (mpcke == 1) {
mpcclick = encodeURIComponent("adfarm.mediaplex.com%2Fad%2Fck%2F2397-120913-1658-9%3Fmpt%3D7989669");
mpck = "http://" + mpcclick;
}
else if (mpcke == 2) {
mpcclick2 = encodeURIComponent("adfarm.mediaplex.com%2Fad%2Fck%2F2397-120913-1658-9%3Fmpt%3D7989669");
mpck = "http://" + encodeURIComponent(mpcclick2);
}
else
  {
mpck = ("http://adfarm.mediaplex.com%2Fad%2Fck%2F2397-120913-1658-9%3Fmpt%3D7989669");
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
  mp_html += ' codebase="https://download.macromedia.com/pub/shockwave/cabs/flash/swflash.cab#version=6,0,40,0" id="8416177" name="movie8416177" width="120" height="600">';
  if( mp_swver > 5 ) {
    mp_html += '<param name="FlashVars" value="clickTAG=' + mpvc + mpck  +'">';
    mp_html += '<param name="movie" value="http://dell-approve.iq.pl/tmp/71370_62144_fy12q2_gbl_mb_oa_printer_program_reasons_120x600.swf">';
    mp_html += '<param name="wmode" value="opaque">';
    mp_html += '<param name="allowscriptaccess" value="always">';
  } 
  else {
    mp_html += '<param name="movie" value="http://dell-approve.iq.pl/tmp/71370_62144_fy12q2_gbl_mb_oa_printer_program_reasons_120x600.swf?clickTAG=' + mpvc + mpck  +'">';
  	mp_html += '<param name="wmode" value="opaque">';
  	mp_html += '<param name="allowscriptaccess" value="always">';
  }
  if( mp_swver > 5 ) {
    mp_html += '<embed wmode="opaque" allowscriptaccess="always" name="2397/120913/15_09_2011_gbl_mb_oa_printer_program_reasons_120x600." src="' + mojopro + '2397/120913/15_09_2011_gbl_mb_oa_printer_program_reasons_120x600.swf" FlashVars="clickTAG=' + mpvc + mpck  +'"';
	}
  else {
    mp_html += '<embed wmode="opaque" allowscriptaccess="always" NAME="2397/120913/15_09_2011_gbl_mb_oa_printer_program_reasons_120x600." src="' + mojopro + '2397/120913/15_09_2011_gbl_mb_oa_printer_program_reasons_120x600.swf?clickTAG=' + mpvc + mpck  +'"';
	}
  mp_html += ' swLiveConnect="false" width="120" height="600" type="application/x-shockwave-flash" pluginspage="">';
  mp_html += '</embed>';
  mp_html += '</object>';
  if( window.DocumentWrite )
    DocumentWrite( mp_html );
  else
    document.write( mp_html );
} else if( !( navigator.appName && navigator.appName.indexOf("Netscape") >= 0 && navigator.appVersion.indexOf("2.") >= 0 ) ) {
  document.write('<a href="http://ad.doubleclick.net/click;h=v8/3ba4/3/0/*/b;246574973;0-0;0;64649162;933-120/600;44158493/44176280/1;;~aopt=2/ff/ff/ff;~fdr=241990821;0-0;1;60670875;2321-160/600;42409879/42427666/1;;~aopt=2/1/ff/2;~sscs=?http://adfarm.mediaplex.com/ad/ck/2397-120913-1658-9?mpt=7989669" target="_blank"><img src="http://img-cdn.mediaplex.com/0/2397/120913/15_09_2011_gbl_mb_oa_printer_program_reasons_120x600.gif" width="120" height="600" border="0" alt=""></a>');
}
})();
//-->

