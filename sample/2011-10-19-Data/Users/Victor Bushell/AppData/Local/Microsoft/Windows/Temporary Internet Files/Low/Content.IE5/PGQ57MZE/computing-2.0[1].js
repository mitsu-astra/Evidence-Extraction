
 sfHover = function() {
      if(document.getElementById("nav")) {
	var sfEls = document.getElementById("nav").getElementsByTagName("LI");
	for (var i=0; i<sfEls.length; i++) {
		sfEls[i].onmouseover=function() {
			this.className+=" sfhover";
		}
		sfEls[i].onmouseout=function() {
			this.className=this.className.replace(new RegExp(" sfhover\\b"), "");
		}
	}
     }
}
if (window.attachEvent) window.attachEvent("onload", sfHover); 

paginationDrop = function(action) {
if(document.getElementById("pagination_drop_down")) {
      document.getElementById("pagination_drop_down").style.display = action;
   }
}

function hidebannerdrop(action) { 
if(document.getElementById('rightbanner')) {
   document.getElementById('rightbanner').style.visibility = action;
}
if(document.getElementById('top_banner')) {
   document.getElementById('top_banner').style.visibility = action;
}
var e=document.getElementsByTagName("iframe");
for(var i=0;i<e.length;i++){e[i].style.visibility = action;}
var fembeds=document.getElementsByTagName("embed");
for(var i=0;i<fembeds.length;i++){fembeds[i].style.visibility = action;}
var gobjects=document.getElementsByTagName("object");
for(var i=0;i<gobjects.length;i++){gobjects[i].style.visibility = action;}
}

function GetCookie (name) { 
var arg = name + "="; 
var alen = arg.length;  
var clen = document.cookie.length; 
var i = 0;  
while (i < clen) { 
var j = i + alen;  
if (document.cookie.substring(i, j) == arg)  
return getCookieVal (j); 
i = document.cookie.indexOf(" ", i) + 1;    
if (i == 0) break;  
} 
return null;
}
function getCookieVal(offset) {
var endstr = document.cookie.indexOf (";", offset);
if (endstr == -1)
endstr = document.cookie.length;
return unescape(document.cookie.substring(offset, endstr));
}

function createXMLHttp() {
    if (typeof XMLHttpRequest != "undefined") {
        return new XMLHttpRequest();
    } else if (window.ActiveXObject) {
      var aVersions = [ "MSXML2.XMLHttp.5.0",
        "MSXML2.XMLHttp.4.0","MSXML2.XMLHttp.3.0",
        "MSXML2.XMLHttp","Microsoft.XMLHttp"
      ];

      for (var i = 0; i < aVersions.length; i++) {
        try {
            var oXmlHttp = new ActiveXObject(aVersions[i]);
            return oXmlHttp;
        } catch (oError) {/*Do nothing*/}
      }
    }
    throw new Error("XMLHttp object could be created.");
}

var bom_oXmlHttp;

var bom_oXmlHttpSpell;

//Populate an element with the response from a URL (must be within same domain - due to access restrictions)
function GetContent(elementId, url, append)
{
    if (typeof bom_oXmlHttp == "undefined") {
       bom_oXmlHttp = createXMLHttp(); //Create a XMLHttp object
    }
    if (typeof bom_oXmlHttp != "undefined") {
    bom_oXmlHttp.onreadystatechange = function () //do this when the status changes
    {
        if (bom_oXmlHttp.readyState == 4) //response is complete
        {
            if (append==false) document.getElementById(elementId).innerHTML ="";
            if (bom_oXmlHttp.status == 200) //response status is success
                document.getElementById(elementId).innerHTML +=bom_oXmlHttp.responseText;
            else 
                document.getElementById(elementId).innerHTML += '<b>Error:</b>'+bom_oXmlHttp.status+' ['+bom_oXmlHttp.statusText+']<br /><b>Url:</b>'+url;
        }
    };
    if ((bom_oXmlHttp.readyState == 4) || (bom_oXmlHttp.readyState == 0)) {
      bom_oXmlHttp.open("GET", url, true); // open(HTTP_REQUEST_TYPE, URL, ASYNC_REQUEST)
      bom_oXmlHttp.send(null);
    }
    }
}

function GetSpellFeedback(check_value)
{
    if (typeof bom_oXmlHttpSpell == "undefined") {
       bom_oXmlHttpSpell = createXMLHttp(); //Create a XMLHttp object
    }
    if (typeof bom_oXmlHttpSpell != "undefined") {
    bom_oXmlHttpSpell.onreadystatechange = function () //do this when the status changes
    {
        if (bom_oXmlHttpSpell.readyState == 4) //response is complete
        {
            if (bom_oXmlHttpSpell.status == 200) {
			   if(bom_oXmlHttpSpell.responseText) {
                               if (typeof spell_error_exist != "undefined") {
                                   if (typeof spell_click_back != "undefined") { 
                                     if(!spell_click_back) {
                                      spell_error_exist = 1;
                                     }
                                   }
                               }
			       var question_change_text = document.getElementById('side_question_helper'); if (typeof document.body.style.maxHeight != 'undefined') { document.getElementById(question_helper_visible).style.display='none'; question_helper_visible = 'body_question_helper'; document.getElementById('body_question_helper').style.marginTop = '-10px'; document.getElementById('body_question_helper').style.display='block'; question_change_text = document.getElementById('body_question_helper_inner'); } question_change_text.innerHTML='<div style=\'font-weight: bold; margin-top: 5px; color: #C90000;\'><big>Spelling Errors Detected</big></div><div style=\'margin-top: 10px;\'>&raquo; <b>Spelling errors</b> have been detected.</div><div style=\'margin-top: 5px;\'>&raquo; Please <b>correct</b> these errors if possible.</div><div style=\'margin-top: 5px;\'>&raquo; Here are some suggestions:</div>' + bom_oXmlHttpSpell.responseText; if(typeof spell_html_out != "undefined") { spell_html_out = question_change_text.innerHTML; }
			   }
			}
        }
    };
    if ((bom_oXmlHttpSpell.readyState == 4) || (bom_oXmlHttpSpell.readyState == 0)) {
      bom_oXmlHttpSpell.open("POST", '/cgi-bin/spellcheck.pl', true); // open(HTTP_REQUEST_TYPE, URL, ASYNC_REQUEST)
	  bom_oXmlHttpSpell.setRequestHeader("Content-Type", "application/x-www-form-urlencoded");
      bom_oXmlHttpSpell.send("postin="+check_value);
    }
    }
}

var tooltip=function(){
	var id = 'tt';
	var top = 3;
	var left = 3;
	var maxw = 400;
	var speed = 10;
	var timer = 20;
	var endalpha = 95;
	var alpha = 0;
	var tt,t,c,b,h;
	var ie = document.all ? true : false;
	return{
		show:function(v,w){
			if(tt == null){
				tt = document.createElement('div');
				tt.setAttribute('id',id);
				t = document.createElement('div');
				t.setAttribute('id',id + 'top');
				c = document.createElement('div');
				c.setAttribute('id',id + 'cont');
				b = document.createElement('div');
				b.setAttribute('id',id + 'bot');
				tt.appendChild(t);
				tt.appendChild(c);
				tt.appendChild(b);
				document.body.appendChild(tt);
				tt.style.opacity = 0;
				tt.style.filter = 'alpha(opacity=0)';
				document.onmousemove = this.pos;
			}
			tt.style.display = 'block';
			c.innerHTML = v;
			tt.style.width = w ? w + 'px' : 'auto';
			if(!w && ie){
				t.style.display = 'none';
				b.style.display = 'none';
				tt.style.width = tt.offsetWidth;
				t.style.display = 'block';
				b.style.display = 'block';
			}
			if(tt.offsetWidth > maxw){tt.style.width = maxw + 'px'}
			h = parseInt(tt.offsetHeight) + top;
			clearInterval(tt.timer);
			tt.timer = setInterval(function(){tooltip.fade(1)},timer);
			clearInterval(tt.close_timer);
			tt.close_timer = setInterval(function(){tooltip.hide()},3000);
		},
		pos:function(e){
			var u = ie ? event.clientY + document.documentElement.scrollTop : e.pageY;
			var l = ie ? event.clientX + document.documentElement.scrollLeft : e.pageX;
			tt.style.top = (u - h) + 'px';
			tt.style.left = (l + left) + 'px';
		},
		fade:function(d){
			var a = alpha;
			if((a != endalpha && d == 1) || (a != 0 && d == -1)){
				var i = speed;
				if(endalpha - a < speed && d == 1){
					i = endalpha - a;
				}else if(alpha < speed && d == -1){
					i = a;
				}
				alpha = a + (i * d);
				tt.style.opacity = alpha * .01;
				tt.style.filter = 'alpha(opacity=' + alpha + ')';
			}else{
				clearInterval(tt.timer);
				if(d == -1){tt.style.display = 'none'}
			}
		},
		hide:function(){
			clearInterval(tt.timer);
			clearInterval(tt.close_timer);
			tt.timer = setInterval(function(){tooltip.fade(-1)},timer);
		}
	};
}();

BOMshowMore = function(){
	var oElt = document.getElementById('RT-list');
		var aItems = oElt.getElementsByTagName('LI');	
			for (var i = aItems.length - 1; i >= 0; i--){
				aItems[i].className = '';
	}
}

function BOMgo(sUrl, newWin){
    var keyStr = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=";
    var chr1,
    chr2,
    chr3,
    enc1,
    enc2,
    enc3,
    enc4;
    var output = "";
    var i = 0;
    sUrl = sUrl.replace(/-/g, "+").replace(/_/g, "=").replace(/\./g, "/");
    if (sUrl.match("/[^A-Za-z0-9+\\/=]/")) {
        return "";
    }
    do {
        enc1 = keyStr.indexOf(sUrl.charAt(i++));
        enc2 = keyStr.indexOf(sUrl.charAt(i++));
        enc3 = keyStr.indexOf(sUrl.charAt(i++));
        enc4 = keyStr.indexOf(sUrl.charAt(i++));
        chr1 = (enc1 << 2) | (enc2 >> 4);
        chr2 = ((enc2 & 15) << 4) | (enc3 >> 2);
        chr3 = ((enc3 & 3) << 6) | enc4;
        output += String.fromCharCode(chr1);
        if (enc3 != 64) {
            output += String.fromCharCode(chr2);
        }
        if (enc4 != 64) {
            output += String.fromCharCode(chr3);
        }
        chr1 = chr2 = chr3 = enc1 = enc2 = enc3 = enc4 = "";
    }
    while (i < sUrl.length);
	output = output.replace(/&amp;/gi,"&");
	if(newWin)
	  window.open(output);
	 else
	   window.location.href = output;
}

function BOMdecode(sUrl){
    var keyStr = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=";
    var chr1,
    chr2,
    chr3,
    enc1,
    enc2,
    enc3,
    enc4;
    var output = "";
    var i = 0;
    sUrl = sUrl.replace(/-/g, "+").replace(/_/g, "=").replace(/\./g, "/");
    if (sUrl.match("/[^A-Za-z0-9+\\/=]/")) {
        return "";
    }
    do {
        enc1 = keyStr.indexOf(sUrl.charAt(i++));
        enc2 = keyStr.indexOf(sUrl.charAt(i++));
        enc3 = keyStr.indexOf(sUrl.charAt(i++));
        enc4 = keyStr.indexOf(sUrl.charAt(i++));
        chr1 = (enc1 << 2) | (enc2 >> 4);
        chr2 = ((enc2 & 15) << 4) | (enc3 >> 2);
        chr3 = ((enc3 & 3) << 6) | enc4;
        output += String.fromCharCode(chr1);
        if (enc3 != 64) {
            output += String.fromCharCode(chr2);
        }
        if (enc4 != 64) {
            output += String.fromCharCode(chr3);
        }
        chr1 = chr2 = chr3 = enc1 = enc2 = enc3 = enc4 = "";
    }
    while (i < sUrl.length);
	output = output.replace(/&amp;/gi,"&");
	return output;
}

function ConversionAFCount(g_action, g_num)
{
try {
if(typeof(_gaq)=='object') {
_gaq.push(['t2._trackEvent', 'OutClick', g_action, 'NumbR_' + g_num]);
}
}catch(err){}
return true;
}

function unhelpful_answer (post_id, sstring) {
 document.getElementById('ans' + post_id).innerHTML =  '<div class="helpful_post_inner"><div class="helpful_post_inner_close"><A style="cursor: pointer;" onclick="if (typeof helpful_post_visibile != \'undefined\') { helpful_post_visibile = 0; } document.getElementById(\'ans' + post_id + '\').style.display = \'none\';"><IMG border="0" SRC="http://static.computing.net/img/helpful_close.png"></A></div><div class="helpful_post_inner_a">Ask Our Community</div><div class="helpful_post_inner_b">We have thousands of users waiting to help!</div><FORM style="margin: 0; padding: 0;" METHOD="POST" ACTION="http://www.computing.net/askquestion/"><INPUT TYPE="text" name="body" value="' + sstring + '" maxlength="45" style="border: 1px solid #C0CBD1; font-size:26px; height:30px; width:350px; float: left; margin: 5px 5px 3px 0px;"> <INPUT TYPE="IMAGE" VALUE="submit" class="in_sprites ask_now" src="http://static.computing.net/img/space.gif" border="0" style="float: left; margin: 5px 0px 3px 0px;"></FORM><div class="helpful_post_inner_c">Example: Hard Drive Not Detected on My PC</div></div>';
 document.getElementById('ans' + post_id).style.display = 'block';
}

function get_helpful_data (post_id, sstring) {
  document.write('<div STYLE="float: left; text-align: left; visibility: hidden;" id="help' + post_id + '"><div style="float: left; margin: 3px 5px 0px 0px;"><b>Was this helpful?</b></div><A onclick="GetContent( \'great' + post_id + '\',  \'/cgi-bin/great_answer_vote.pl?' + post_id + '\', false ); document.getElementById(\'help' + post_id + '\').innerHTML = \'<div style=\\\'float: left; margin: 0px 5px 0px 0px; font-weight: bold;\\\'>Thanks for your feedback!</div>\';" style="float: left; margin-right: 3px; cursor: pointer;"><IMG class="in_sprites yes" src="http://static.computing.net/img/space.gif" border="0"></A><A onclick="helpful_post_visibile = 1; unhelpful_answer(\'' + post_id + '\',\'' + sstring + '\');" style="float: left; cursor: pointer;"><IMG class="in_sprites no" src="http://static.computing.net/img/space.gif" border="0"></A></div>');
}

function build_reply_form(f_post_id, f_directory, f_subject) {
  document.write('<div id="form_div"><div class="ask_main_container"><div class="title_a">Post Reply!</div><fieldset style="width: 570px; border: 0; padding: 0; margin: 0;"><form style="width: 550px; padding: 0; margin: 0;" method=POST action="/cgi-bin/post_store.pl?' + f_directory + '" id="form1" name="form1"><input type=hidden name="followup" value="' + f_post_id + '"><input type=hidden name="origemail" value="none@none.com"><input type=hidden name="origsubject" value="'+ f_subject + '"><input type=hidden name="subject" value="'+ f_subject + '"><div><img class="in_sprites bold" src="http://static.computing.net/img/space.gif" onClick="insertAtCursor(document.form1.body, \'&lt;b&gt;&lt;/b&gt;\',3)"> <img class="in_sprites italics" src="http://static.computing.net/img/space.gif" onClick="insertAtCursor(document.form1.body, \'&lt;i&gt;&lt;/i&gt;\',3)"> <img class="in_sprites strikethrough" src="http://static.computing.net/img/space.gif" onClick="insertAtCursor(document.form1.body, \'&lt;s&gt;&lt;/s&gt;\',3)"> <img class="in_sprites hyperlink" src="http://static.computing.net/img/space.gif" onClick="insertAtCursor(document.form1.body, \'&lt;a href=&quot;&quot;&gt;&lt;/a&gt;\',9)"> <img class="in_sprites code" src="http://static.computing.net/img/space.gif" onClick="insertAtCursor(document.form1.body, \'&lt;pre&gt;&lt;/pre&gt;\',5)"></div><textarea style="width: 500px; height: 145px;" id="body" name="body" COLS=45 ROWS=10 wrap="soft"></textarea><div style="clear: both;"></div><input type=submit style="margin-top: 5px; margin-left: 245px;" value="Submit Follow Up"> <input type="submit" value="Preview Follow Up" name="preview"></form></fieldset></div><div class="ask_main_container_bottom"></div></div><BR>');
}

function insertAtCursor(myField, myValue, myOffset) {
//IE support
if (document.selection) {
myField.focus();
sel = document.selection.createRange();
var orig_pos = myField.createTextRange().text.length;
sel.text = myValue;
var range = myField.createTextRange();
range.move('character', orig_pos + myOffset);
range.select();
}
//MOZILLA/NETSCAPE support
else if (myField.selectionStart || myField.selectionStart == '0') {
var startPos = myField.selectionStart;
var endPos = myField.selectionEnd;
myField.value = myField.value.substring(0, startPos)
+ myValue
+ myField.value.substring(endPos, myField.value.length);
myField.focus();
myField.selectionStart = startPos + myOffset;
myField.selectionEnd = startPos + myOffset;
} else {
myField.value += myValue;
myField.focus();
}
}
