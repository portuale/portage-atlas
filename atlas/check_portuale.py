"""Fork counts of portuale.db against a second walk of the syntax trees.

    .venv/bin/python -m atlas.check_portuale
"""
import collections, re, sqlite3, os, sys
from atlas import ex_rs
from tree_sitter import Parser
db=sqlite3.connect('portuale.db'); rev=db.execute("select value from meta where key='commit'").fetchone()[0]
root='.cache/portuale-'+rev[:12]
kinds={'if_expression':'if','match_expression':'match','for_expression':'for','while_expression':'while','loop_expression':'loop','try_expression':'?'}
want=collections.Counter(); got=collections.Counter(); diff=collections.Counter()
for path,in db.execute("select path from file where lang='rust'"):
    t=Parser(ex_rs.LANG).parse(open(os.path.join(root,path),'rb').read())
    w=collections.Counter()
    def go(n,infn):
        for c in n.named_children:
            if any(re.search(r"cfg\((all\()?\s*test\b|^#\[test\]",a) for a in ex_rs.attributes(c)) or c.type=='token_tree': continue
            inside=infn or c.type=='function_item'
            if inside and c.type in kinds: w[kinds[c.type]]+=1
            go(c,inside)
    go(t.root_node,False)
    g=collections.Counter(dict(db.execute("select b.kind,count(*) from branch b join func f on f.id=b.func where f.path=? and b.kind in ('if','match','for','while','loop','?') group by 1",(path,))))
    want+=w; got+=g
    if w!=g: diff[path]=sum((w-g).values())+sum((g-w).values())
print('independent',dict(want)); print('in db      ',dict(got)); print('files differing',len(diff),diff.most_common(5))
