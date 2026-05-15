document.addEventListener('DOMContentLoaded',()=>{
    const links=document.querySelectorAll('.nav-link');
    links.forEach(link=>{link.addEventListener('click',function(e){links.forEach(l=>l.classList.remove('active'));this.classList.add('active');})});
    const statusDiv=document.querySelector('.nav-status');
    if(statusDiv) setInterval(()=>{const rand=Math.random();if(rand>0.9)statusDiv.style.textShadow='0 0 8px #2ecc71';else statusDiv.style.textShadow='none';},1000);
    console.log('DREAM MACHINE ONLINE');
});
