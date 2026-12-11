// Tiny renderer for the portfolio's templates: {{ path }}, <sc-for list as>, <sc-if value>, onClick.
(function () {
  const tpl = document.getElementById('dc');
  const logicSrc = document.getElementById('dc-logic').textContent;
  const root = document.getElementById('app');
  const HOLE = /\{\{\s*([^}]+?)\s*\}\}/g;
  const get = (path, scope) => {
    if (path === 'true') return true;
    if (path === 'false') return false;
    return path.split('.').reduce((o, k) => (o == null ? undefined : o[k]), scope);
  };
  const whole = (s) => { const m = /^\s*\{\{\s*([^}]+?)\s*\}\}\s*$/.exec(s || ''); return m ? m[1] : null; };
  const fill = (s, scope) => s.replace(HOLE, (_, p) => { const v = get(p, scope); return v == null ? '' : String(v); });

  function renderChildren(parent, out, scope) {
    for (const n of parent.childNodes) renderNode(n, out, scope);
  }
  function renderNode(n, out, scope) {
    if (n.nodeType === 3) { out.appendChild(document.createTextNode(fill(n.nodeValue, scope))); return; }
    if (n.nodeType !== 1) return;
    const tag = n.localName;
    if (tag === 'sc-for') {
      const list = get(whole(n.getAttribute('list')), scope) || [];
      const as = n.getAttribute('as');
      list.forEach((item) => renderChildren(n, out, Object.assign({}, scope, { [as]: item })));
      return;
    }
    if (tag === 'sc-if') {
      if (get(whole(n.getAttribute('value')), scope)) renderChildren(n, out, scope);
      return;
    }
    const el = n.namespaceURI === 'http://www.w3.org/2000/svg'
      ? document.createElementNS(n.namespaceURI, n.localName) : document.createElement(n.localName);
    for (const a of n.attributes) {
      if (a.name.toLowerCase() === 'onclick') {
        const fn = get(whole(a.value), scope);
        if (typeof fn === 'function') el.addEventListener('click', fn);
      } else el.setAttribute(a.name, fill(a.value, scope));
    }
    renderChildren(n.content || n, el, scope);
    out.appendChild(el);
  }

  let comp;
  window.DCLogic = class { constructor(p) { this.props = p || {}; this.state = {}; } setState(o) { Object.assign(this.state, o); render(); } };
  const Component = new Function(logicSrc + '\n;return Component;')();
  comp = new Component({});
  function render() {
    const frag = document.createDocumentFragment();
    renderChildren(tpl.content, frag, comp.renderVals());
    root.replaceChildren(frag);
    document.dispatchEvent(new Event('dc:render'));
  }
  render();
})();
