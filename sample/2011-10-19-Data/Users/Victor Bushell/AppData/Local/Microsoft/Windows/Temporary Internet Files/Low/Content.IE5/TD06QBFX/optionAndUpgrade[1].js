/*
 *================================================================
 *
 * Copyright: 	P&O Ferries Ltd - All rights reserved 
 *
 *================================================================
 */

/*
 * Operations for the options page
 */

var classBoldSelect = "";

$(document).ready( function () {
	//Whenever any options are changed then indicate that the price needs to be recalculated.
	$("select, input:radio").change( function() {
			$(this).addClass("Bold");
			$("#BookingPrice").attr("class", "BookingPriceGrey");
			$("#priceInfo2").attr("class", "GreyShade Bold");
			$("#recalButton, #recalButton2").addClass("Bold");
	});
});