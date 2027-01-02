/* Conversion signals for Google Tag Manager. Pushes named events into window.dataLayer.
   Sends no names, emails, phone numbers or form text. Does nothing visible until a Tag Manager container is installed.
   Events: ticket_click, whatsapp_click, email_click, phone_click, updates_form_submit. */
(function(){
function ev(n,p){try{p=p||{};p.event=n;p.page_path=location.pathname;(window.dataLayer=window.dataLayer||[]).push(p)}catch(e){}}
document.addEventListener('click',function(e){
  var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;
  var h=a.getAttribute('href')||'';
  if(/wa\.me|api\.whatsapp\.com/.test(h)){ev(/ticket/i.test(h)?'ticket_click':'whatsapp_click',{link_url:h.split('?')[0]})}
  else if(h.indexOf('mailto:')===0)ev('email_click');
  else if(h.indexOf('tel:')===0)ev('phone_click');
});
document.addEventListener('submit',function(){ev('updates_form_submit')},true);
})();
