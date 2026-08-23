/*
  * Cookie Monster - A javascript cookie library 
  * v0.0.1
  * https://github.com/jgallen23/cookie-monster
  * copyright JGA 2011
  * MIT License
  */
!function(a,b){if(typeof module!="undefined"&&module.exports){module.exports=b()}else{if(typeof define=="function"&&typeof define.amd=="object"){define(b)}else{this[a]=b()}}}("monster",function(){var a=function(){return{set:function(d,e,g,f){var c=new Date(),b="";f=f||"/";if(g){c.setTime(c.getTime()+(g*24*60*60*1000));b="; expires="+c.toGMTString()}document.cookie=d+"="+e+b+"; path="+f},get:function(d){var f=d+"=";var b=document.cookie.split(";");for(var e=0;e<b.length;e++){var g=b[e];while(g.charAt(0)==" "){g=g.substring(1,g.length)}if(g.indexOf(f)===0){return g.substring(f.length,g.length)}}return null},remove:function(b){this.set(b,"",-1)}}}();return a});
/*
  * Dice Roll - A javascript A/B library 
  * v0.0.1
  * https://github.com/jgallen23/dice-roll
  * copyright JGA 2011
  * MIT License
  */
!function(a,b){if(typeof module!="undefined"&&module.exports){module.exports=b()}else{if(typeof define=="function"&&typeof define.amd=="object"){define(b)}else{this[a]=b()}}}("DiceRoll",function(){var a=function(b,l,f,k){f=f||7;var j="diceroll-"+b;var g=(typeof ender!=="undefined")?require("cookie-monster"):window.monster;var d=(g)?g.get(j):false;if(!d){var h=1000;var i=l/100;var e=Math.floor(Math.random()*h+1);var c=((h*i)>=e)?1:0;if(g){g.set(j,c,f)}k(c)}else{k(d)}};return a});new DiceRoll("indie",50,7,function(a){dmjs.indieABTest=a;setTimeout(function(){$("meta[name=exp_page]").attr("content",(parseInt(a,10)===0)?"GroupA":"GroupB")},200)});