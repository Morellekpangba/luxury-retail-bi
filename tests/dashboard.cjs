/* Run the standalone page logic with a minimal DOM in Node.js. */
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync('dashboard.html','utf8');
const elements = {};
const document = {
    getElementById(id) {
        return elements[id] ??= {value:'', options:[], add(option){this.options.push(option.value)}};
    }
};
class Option {
    constructor(label,value){this.value=value}
}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{document,Option});
const initial = elements.metrics.innerHTML;
assert.match(initial.replace(/\s/g,''), /6708965/);
for (const city of ['',...elements.city.options]){
    for (const channel of ['',...elements.channel.options]){
        for (const category of ['',...elements.category.options]){
            elements.city.value = city;
            elements.channel.value = channel;
            elements.category.value = category;
            elements.city.onchange();
            assert.doesNotMatch(elements.metrics.innerHTML,/NaN|Infinity/);
            assert.equal(elements.bars.innerHTML.match(/class="month"/g).length,12);
            assert.equal(elements.lines.innerHTML.match(/<tr>/g).length,channel ? 1 : 2);
        }
    }
}
elements.reset.onclick();
assert.equal(elements.metrics.innerHTML,initial);
console.log('Filters and reset OK');
