$(document).ready(function(){

    // Lógica para hacer que el menú lateral se despliegue
    $('.nav-btn-submenu').on('click', function(e){
        // Previene que el navegador salte a la parte superior de la página
        e.preventDefault(); 
        
        // Selecciona el submenú que está justo después del enlace en el que se hizo clic
        var submenu = $(this).next('ul'); 
        
        // Selecciona el ícono de la flecha dentro del enlace
        var icon = $(this).children('i.fa-chevron-down');
        
        // Muestra u oculta el submenú con una animación suave
        submenu.slideToggle(300);
        
        // Rota el ícono de la flecha 180 grados
        icon.toggleClass('fa-rotate-180');
    });

    // Lógica para mostrar u ocultar toda la barra lateral (para la vista móvil)
    $('.show-nav-lateral').on('click', function(e){
        e.preventDefault();
        $('.nav-lateral').toggleClass('active');
        $('.page-content').toggleClass('active');
    });

});