/*1317865966,169775813*/

if (window.CavalryLogger) { CavalryLogger.start_js(["V+DHC"]); }

if(window.external&&'msIsSiteMode' in external&&external.msIsSiteMode())(function(){var d=window.external;var c=URI('/images/icons/app/notif.ico').getQualifiedURI().toString();var b={messages:0,notifications:0,requests:0};var a=function(f,e){b[e.jewel]=e.count;if(b.requests+b.messages+b.notifications>0){d.msSiteModeSetIconOverlay(c);}else d.msSiteModeClearIconOverlay();};d.msSiteModeClearIconOverlay();Arbiter.subscribe('jewel/count-updated',a);})();