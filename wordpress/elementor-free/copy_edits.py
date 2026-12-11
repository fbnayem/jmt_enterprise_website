"""Copy changes for the free WordPress build (no photo upload, no saved drafts in the Fluent Forms quote form).
Writes export/page-<slug>.json element trees for the pages that change."""
import json, os, sys
kit = sys.argv[1]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export')
E = {
 'home': ('101', [("Add photos if you have them.", "You can email photos too.")]),
 'services': ('102', [("Add photos if you have them.", "You can email photos too."),
     ("Photos from the listing help JMT understand the size of the item.", "Photos from the listing help JMT understand the size of the item. Email them to support@jmtenterprise.net after you send your request.")]),
 'faqs': ('105', [("You can add up to five JPEG, PNG or WebP images to your request, or send the request without them.",
     "After you send your request, you can email up to five photos to support@jmtenterprise.net, or send the request without them.")]),
 'privacy-policy': ('109', [
     ("and any item photos you choose to add.", "and any item photos you choose to email to us."),
     ("Requests are kept in a private database and photos in private storage. Our staff open photos through links that expire. Location details embedded in photos are removed when they are uploaded.",
      "Requests are kept in this website's private database, which only JMT staff can sign in to. Photos you email to us are kept in our email account."),
     ("(hosting, the database and photo storage, and email delivery)", "(website hosting and email delivery)"),
     ("count page visits and form steps only", "count page visits only"),
     (" The quote form saves your progress in your own browser so you can pick up where you left off.", ""),
 ]),
}
for slug, (fid, reps) in E.items():
    s = open(os.path.join(kit, 'content/page/%s.json' % fid)).read()
    for a, b in reps:
        n = s.count(a)
        if n == 0: sys.exit('missing in %s: %s' % (slug, a))
        s = s.replace(a, b)
    d = json.loads(s)
    json.dump(d['content'], open(os.path.join(out, 'page-%s.json' % slug), 'w'))
    print(slug, 'ok', len(reps))
