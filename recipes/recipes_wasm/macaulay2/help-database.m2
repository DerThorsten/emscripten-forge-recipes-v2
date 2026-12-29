debug Core
pkg := loadPackage(PKG, LoadDocumentation => true, DebuggingMode => true, Reload => true);
use pkg;
currentPackage = pkg;
rawDoc := pkg#"raw documentation";
-- the nodes of installPackage
fkeys := unique apply(nonnull join(
    apply(pairs pkg.Dictionary, (name, sym) ->
	if not match("\\$", name) then makeDocumentTag(sym, Package => pkg)),
    apply(values rawDoc, rawdoc -> rawdoc.DocumentTag),
    {makeDocumentTag(pkg#"pkgname", Package => pkg)}), format);
makeDirectory databaseDirectory(Layout#1, PREFIX, PKG);
docdir := PREFIX | replace("PKG", PKG, Layout#1#"packagedoc");
makeDirectory docdir;
docdir | ".keep" << close;
db := openDatabaseOut databaseFilename(Layout#1, PREFIX, PKG);
scan(fkeys, fkey -> if rawDoc#?fkey then
    db#fkey = evaluateWithPackage(getpkg "Text", rawDoc#fkey, toExternalString));
close db;
