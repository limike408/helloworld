/**
 * visualization.html - main index.js
 * Minimal implementation for BigDataView-style book ranking charts
 */
$(function() {
    // === Book ranking scroll ===
    var $cons = $('.con');
    var currentIdx = 0;
    var CON_COUNT = $cons.length;
    if (CON_COUNT === 0) return;

    // Clone for seamless loop
    $cons.each(function() {
        $(this).find('li').each(function() {
            $(this).hover(function() {
                $(this).addClass('active').siblings().removeClass('active');
            });
        });
    });

    // Auto-rotate book list
    setInterval(function() {
        $cons.hide().eq(currentIdx).fadeIn(400);
        $cons.eq(currentIdx).find('li').first().addClass('active').siblings().removeClass('active');
        currentIdx = (currentIdx + 1) % CON_COUNT;
    }, 4000);

    $cons.not(':first').hide();
    $cons.first().find('li').first().addClass('active');

    // === Area bar widths ===
    $('.bar-in').each(function() {
        var parentWidth = $(this).parent().width();
        var innerWidth = Math.random() * 0.6 + 0.3; // 30%~90%
        $(this).css('width', (innerWidth * 100).toFixed(1) + '%');
    });
});
