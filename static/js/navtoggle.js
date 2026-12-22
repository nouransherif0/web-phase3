//opens and closes the mobile navigation menu
var btn = document.getElementById('navtogglebtn');
var header=document.getElementById('sitenavbar');

if(btn && header){
  btn.addEventListener('click', function(){
    header.classList.toggle('nav-open');
  });
}
