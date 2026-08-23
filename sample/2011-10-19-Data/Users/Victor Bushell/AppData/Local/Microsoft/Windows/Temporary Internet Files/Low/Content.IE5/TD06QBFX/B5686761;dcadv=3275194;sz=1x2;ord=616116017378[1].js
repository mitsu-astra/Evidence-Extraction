document.write('');


var engines=new Array();
var i=0;

engines[i++]=new Array(".google.","q","http://ad.doubleclick.net/clk;243498473;67156316;s;~ns=1","[.]google[.].*\/<incl>$",".*","");
engines[i++]=new Array(".yahoo.","p&q","http://ad.doubleclick.net/clk;243498471;67156313;n;~ns=1","[.]yahoo[.].*\/<incl>$",".*","");
engines[i++]=new Array(".msn.&.live.&.bing.","q&text","http://ad.doubleclick.net/clk;243498472;67156314;p;~ns=1","[.]msn[.].*\/<incl>$&[.]live[.].*\/<incl>$&[.]bing[.].*\/<incl>$",".*","mkt&scope");
engines[i++]=new Array(".aol.","q&query&encquery&k","http://ad.doubleclick.net/clk;243498478;67156322;u;~ns=1","[.]aol[.].*\/<incl>$",".*","");
engines[i++]=new Array(".ask.","q&a","http://ad.doubleclick.net/clk;243498482;67156326;t;~ns=1","[.]ask[.].*\/<incl>$",".*","");

var flArr=new Array("^utm[_]medium[=]cpc$");

var th="^^";

if (document.referrer && location.href){	
	if (location.protocol=="http:" || location.protocol=="https:"){
		var ref=document.referrer;
		var loc="://"+location.host+location.pathname+location.hash;
		var qs=location.search;
		var d=ref.substring(0,ref.indexOf("?"));
		var s=ref.substring(ref.indexOf("?")+1);
		var st="";
		if (s){ 	
			var seFound=false;
			var isNatural=true;
			if (d.indexOf(";")>0){
				d=d.substring(0,d.indexOf(";"));
			}
			if (qs) {
				qs=qs.substring(1);
				if (flArr.length>0){
					var qsArr=qs.split("&");
					for(i=0; isNatural && i<qsArr.length; i++){
						for(var j=0; j<flArr.length && isNatural; j++){
							var m=new RegExp(flArr[j],"i");
							if(qsArr[i].match(m)){
								isNatural=false;
							}
						}
					}
				}
			}
			for(i=0; isNatural && !seFound && i<engines.length; i++){
				var seArr=engines[i][0].split("&");
				for(var j=0; !seFound && j<seArr.length; j++){
					if(d.indexOf(seArr[j])>0){
						seFound=true;
						var stpArr=engines[i][1].split("&");
						for(var x=0; x<stpArr.length; x++){
							st=getParameterValue(s,stpArr[x],"&","=");
							st=formatSearchTerm(st);
							if (st){
								var inclArr=engines[i][4].split("&");
								var match=false;
								for(w=0; !match && w<inclArr.length; w++){
									var pattArr=engines[i][3].split("&");
									for (var y=0; !match && y<pattArr.length; y++){
										var patt=pattArr[y].replace("<incl>",inclArr[w]);
										m=new RegExp(patt,"i");
										if(d.match(m)){
											match=true;
										}
									}
								}
								if(match){
									var b=engines[i][2];
									if (b){
										var r="";
										if (d.indexOf("://")>0){
											r=d.substring(d.indexOf("://")+3);
										}
										else{
											r=d;
										}
										var p=engines[i][5];
										if (p){
											var c="";
											var propArr=p.split("&");
											for (var z=0; z<propArr.length; z++){
												c=getParameterValue(s,propArr[z],"&","=");
												if (c){
													r=r+"&"+propArr[z]+"="+c;
												}
											}
										}		
										if (stpArr[x]=="encquery"){
											st=st+"_aolencquery";
										} 
										st=st.replace(/\?/g,escape("?"));
										st=st.replace(/\,/g,escape(","));
										st=st.replace(/;/g,escape(";"));
										var u=escape(st)+th+escape(r)+th+escape(loc)+th+escape(qs);  
										u=u.replace(/http/g,"ptth");
										pix=new Image();
										pix.src=b+";u="+u+";?http://s0.2mdn.net/dot.gif";	
									}
									break;
								}
							}
						}
					}
				}
			}
		}
	}
}

function getParameterValue(searchString,key,kvDelim,kvSep){
	var dataArr=searchString.split(kvDelim);
	for(var j=0; j<dataArr.length; j++){
		var ar=dataArr[j].split(kvSep);
		if(ar[0]==key){
			if (ar[1]){
				return trim(ar[1]);
			}
			else {
				return "";
			}
		}
	}
	return "";
}

function formatSearchTerm(searchTerm){
	return searchTerm.replace(/\s{1,}/g, " ");
}

function trim(sval){
	return sval.replace(/^\s*/, "").replace(/\s*$/, "");
}

// -->

document.write('');
