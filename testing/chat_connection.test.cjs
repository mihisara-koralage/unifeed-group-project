// Exercise the real chat script with a controlled clock and WebSocket transport.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {runInNewContext} = require('node:vm');
const script = readFileSync(join(__dirname, '../static/js/chat.js'), 'utf8');

function setup() {
  let now = 0, nextId = 0;
  const timers = new Map(), elements = new Map();
  function element(selector) {
    if (!elements.has(selector)) elements.set(selector, {
      value: '', hidden: false, style: {}, dataset: {}, handlers: {},
      scrollHeight: 100, scrollTop: 0, clientHeight: 100,
      addEventListener(name, fn) { this.handlers[name] = fn; },
      querySelector: element,
    });
    return elements.get(selector);
  }
  const root = element('[data-chat]');
  Object.assign(root.dataset, {userId:'1', wsPath:'/ws/chat/1/'});
  element('[data-chat-history]').querySelector = () => null;
  const window = element('window');
  const sockets = [];
  class Socket {
    static CONNECTING = 0;
    static OPEN = 1;
    constructor() { this.readyState = 0; this.handlers = {}; this.sent = []; sockets.push(this); }
    addEventListener(name, fn) { this.handlers[name] = fn; }
    send(value) { assert.equal(this.readyState, 1); this.sent.push(JSON.parse(value)); }
    open() { this.readyState = 1; this.handlers.open(); }
    close() { this.readyState = 3; this.handlers.close(); }
    receive(data) { this.handlers.message({data:JSON.stringify(data)}); }
  }
  window.WebSocket = Socket;
  runInNewContext(script, {
    document:{querySelector:element}, window, WebSocket:Socket,
    location:{protocol:'http:', host:'localhost'},
    setTimeout(fn, delay) { const id = ++nextId; timers.set(id, {at:now + delay, fn}); return id; },
    clearTimeout(id) { timers.delete(id); },
  });
  function advance(ms) {
    const until = now + ms;
    for (;;) {
      const due = [...timers].filter(([, t]) => t.at <= until).sort((a,b) => a[1].at-b[1].at)[0];
      if (!due) break;
      timers.delete(due[0]); now = due[1].at; due[1].fn();
    }
    now = until;
  }
  return {sockets, advance, element, window, timers};
}

test('idle socket sends keepalives and remains open when pongs arrive', () => {
  const app = setup(), socket = app.sockets[0]; socket.open();
  app.advance(15000); assert.equal(socket.sent[0].type, 'ping');
  socket.receive({type:'pong'});
  app.advance(15000); assert.equal(socket.sent[1].type, 'ping');
  assert.equal(socket.readyState, 1);
});

test('lost heartbeat closes the stale socket and reconnects with the draft intact', () => {
  const app = setup(), socket = app.sockets[0]; socket.open();
  app.element('[data-chat-input]').value = 'Unsent draft';
  app.advance(25000); assert.equal(socket.readyState, 3);
  app.advance(1000); assert.equal(app.sockets.length, 2);
  assert.equal(app.element('[data-chat-input]').value, 'Unsent draft');
});

test('uncertain delivery is never retried automatically', () => {
  const app = setup(), socket = app.sockets[0]; socket.open();
  const input = app.element('[data-chat-input]'); input.value = 'Possibly delivered';
  app.element('[data-chat-form]').handlers.submit({preventDefault(){}});
  socket.close(); app.advance(120000);
  assert.equal(app.sockets.length, 1);
  assert.equal(input.value, 'Possibly delivered');
  assert.match(app.element('[data-chat-feedback]').textContent, /refresh/i);
});

test('retries stop after five failed attempts and manual reconnect works', () => {
  const app = setup(); app.sockets[0].close();
  for (const delay of [1000, 2000, 4000, 8000, 10000]) {
    app.advance(delay); app.sockets.at(-1).close();
  }
  app.advance(60000); assert.equal(app.sockets.length, 6);
  app.element('[data-reconnect]').handlers.click(); assert.equal(app.sockets.length, 7);
});

test('leaving a page cancels reconnect and heartbeat work', () => {
  const app = setup(); app.sockets[0].open();
  app.window.handlers.pagehide(); app.advance(120000);
  assert.equal(app.sockets.length, 1); assert.equal(app.timers.size, 0);
  app.window.handlers.pageshow({persisted:true}); assert.equal(app.sockets.length, 2);
});
