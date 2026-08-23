/*
 *================================================================
 *
 * Copyright: 	P&O Ferries Ltd - All rights reserved 
 *
 *================================================================
 */


var alreadySubmitted = false;

$(document).ready( function() {
	initialiseInputButtons();
	initialiseContinueButton();
});

/*
 * Prevents duplicate form submissions when clicking on the "Continue" button. 
 * Continue buttons should be given the id "ContinueButton" for this to work. 
 */
function initialiseContinueButton() {
	var $button = $("#ContinueButton");
	var $form = $button.parents("form");
	$form.submit( function() {
		if (alreadySubmitted) {
			return false;
		} else {
			alreadySubmitted = true;
			return true;
		}
	});	
}

/*
 * Prevents some browsers (i.e. Internet Explorer) from sending all input buttons
 * in the request instead of just the one that was clicked by disabling the others.
 */
function initialiseInputButtons() {
	var $buttons = $(":button");
	$buttons.each(function() {
		$(this).click( function () {
			disableOtherButtons(this);
		});
	});
}

/*
 * Disables all buttons except the one given
 */
function disableOtherButtons(current) {
	var $buttons = $(":button").not(current);
	$buttons.each(function() {
		$(this).attr("disabled", "disabled");
	});
}


