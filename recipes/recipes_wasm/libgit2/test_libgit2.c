// Commits a file, reads the history back and clones the repository, for each
// object id type (SHA1, SHA256) and reference format (files, reftable).

#include <git2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static void check(int error, const char *what)
{
    if (error < 0) {
        const git_error *e = git_error_last();
        printf("%s failed: %d %s\n", what, error, e ? e->message : "");
        exit(1);
    }
}

static void expect(int ok, const char *what)
{
    if (!ok) {
        printf("not as expected: %s\n", what);
        exit(1);
    }
}

static int checkout_steps = 0;

static int checkout_progress(const char *path, size_t current, size_t total, void *payload)
{
    checkout_steps++;
    return 0;
}

static void commit_and_clone(const char *name, git_oid_t oid_type, git_refdb_t refdb_type)
{
    char path[64], clone_path[64], file[64];
    snprintf(path, sizeof(path), "/%s", name);
    snprintf(clone_path, sizeof(clone_path), "/%s-clone", name);

    git_repository *repo = NULL;
    git_repository_init_options init = GIT_REPOSITORY_INIT_OPTIONS_INIT;
    init.flags = GIT_REPOSITORY_INIT_MKPATH;
    init.initial_head = "main";
    init.oid_type = oid_type;
    init.refdb_type = refdb_type;
    check(git_repository_init_ext(&repo, path, &init), "init");
    expect(git_repository_oid_type(repo) == oid_type, "object id type");

    snprintf(file, sizeof(file), "%s/hello.txt", path);
    FILE *f = fopen(file, "w");
    fputs("hello\n", f);
    fclose(f);

    unsigned int status = 0;
    check(git_status_file(&status, repo, "hello.txt"), "status");
    expect(status == GIT_STATUS_WT_NEW, "untracked file");

    git_index *index = NULL;
    check(git_repository_index(&index, repo), "index");
    check(git_index_add_bypath(index, "hello.txt"), "add");
    check(git_index_write(index), "index write");
    git_index_free(index);

    git_signature *me = NULL;
    check(git_signature_new(&me, "Ada", "ada@example.com", 1234567890, 0), "signature");
    git_commit_create_options options = GIT_COMMIT_CREATE_OPTIONS_INIT;
    options.author = me;
    options.committer = me;
    git_oid commit_id;
    check(git_commit_create_from_stage(&commit_id, repo, "first\n", &options), "commit");
    git_signature_free(me);
    size_t hex_size = oid_type == GIT_OID_SHA256 ? GIT_OID_SHA256_HEXSIZE : GIT_OID_SHA1_HEXSIZE;
    expect(strlen(git_oid_tostr_s(&commit_id)) == hex_size, "length of the commit id");

    git_oid head;
    check(git_reference_name_to_id(&head, repo, "refs/heads/main"), "head");
    expect(git_oid_equal(&head, &commit_id), "main is the new commit");
    printf("%s: %s\n", name, git_oid_tostr_s(&head));
    git_repository_free(repo);

    // libgit2 2.0: the progress callback returns an int (it can cancel).
    checkout_steps = 0;
    git_clone_options clone = GIT_CLONE_OPTIONS_INIT;
    clone.checkout_opts.progress_cb = checkout_progress;
    check(git_clone(&repo, path, clone_path, &clone), "clone");
    expect(checkout_steps > 0, "checkout progress");
    check(git_reference_name_to_id(&head, repo, "HEAD"), "head of the clone");
    expect(git_oid_equal(&head, &commit_id), "the clone has the commit");
    struct stat st;
    snprintf(file, sizeof(file), "%s/hello.txt", clone_path);
    expect(stat(file, &st) == 0 && st.st_size == 6, "file in the clone");
    git_repository_free(repo);
}

int main(void)
{
    check(git_libgit2_init(), "library init");
    int major, minor, revision;
    git_libgit2_version(&major, &minor, &revision);
    expect(major == LIBGIT2_VERSION_MAJOR, "header and library version");

    commit_and_clone("sha1", GIT_OID_SHA1, GIT_REFDB_FILES);
    commit_and_clone("sha256", GIT_OID_SHA256, GIT_REFDB_FILES);
    commit_and_clone("reftable", GIT_OID_SHA1, GIT_REFDB_REFTABLE);

    git_libgit2_shutdown();
    printf("ok\n");
    return 0;
}
