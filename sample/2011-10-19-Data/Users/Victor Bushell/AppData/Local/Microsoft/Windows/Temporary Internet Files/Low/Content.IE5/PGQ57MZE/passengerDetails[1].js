/*
 *================================================================
 *
 * Copyright: 	P&O Ferries Ltd - All rights reserved 
 *
 *================================================================
 */

/*
 * Performs passenger details operations
 */

$(document).ready( function () {
	
	//Automatically select appropriate gender based on selected title
	$("#Title").change( function () {
		var titleSelected = $(this).val();
		var genderDropdown = $("#Gender");
		
		switch(titleSelected) {
		case "Mr":
		case "Master":
		case "Sir":
		case "Lord":
			//Set gender to male
			genderDropdown.val("M");
			break;
		case "Mrs":
		case "Miss":
		case "Ms":
		case "Dame":
		case "Lady":
			//Set gender to female
			genderDropdown.val("F");
			break;
		default:
			//Set gender to "Please Choose"
			genderDropdown.val("PC");
			break;
		}
	});
});
