// Run in the eBay listing form before pressing "List it". Read only: changes nothing.
// Compare the result with the listing file. Every value must match.
(() => {
  const main = document.querySelector('main');
  const text = main.innerText.replace(/\n+/g, '\n');
  const field = (n) => [...main.querySelectorAll('input')]
    .find((i) => (i.getAttribute('aria-label') || i.name) === n);
  const editor = document.querySelector('iframe[id*=rte], iframe[title*=escription]');
  return {
    buyerPays: field('Buyer will pay')?.value,
    quantity: [...main.querySelectorAll('input')]
      .filter((i) => /quantity/i.test((i.name || '') + (i.getAttribute('aria-label') || '')))
      .map((i) => i.value),
    offersOn: field('bestOfferEnabled')?.checked,
    promotedOn: field('promotedListingSelection')?.checked,
    delivery: [...document.querySelectorAll('button[aria-pressed=true]')]
      .map((b) => b.innerText.split('\n')[0]),
    feeIsZero: /£0\.00\nNo transaction fees/.test(text),
    description: editor?.contentDocument?.body.innerText,
  };
})();
