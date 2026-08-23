$(window).load(function(){
	$("#newsWrapper").slideToggle(3000);
	$("#homepushOffers>li:first").fadeIn("slow", function(){
		$(this).next("li").fadeIn("slow", function(){
			$(this).next("li").fadeIn("slow");
			$("#homepushArticle").fadeIn("slow");
		});
	});
	/* Fallback fadein for homepushArticle */
	setTimeout(
		function() {
			$("#homepushArticle:hidden").fadeIn("slow");
		},
		2000
	);
	
	/*
	var heroImageTransition =  "/cs/sf_resources/images/background/transition/" + heroImage;
	setTimeout(
		function() {
			$.ajax({
				url: heroImageTransition,
				type: "HEAD",
				success: function() {
					$("#heroContent").BgImageTransition(heroImageTransition, {
						duration: 3000,
						easing: "linear",
						zindex: 0
					});
				}
			});
		}, 
		3000
	);
	*/
});
