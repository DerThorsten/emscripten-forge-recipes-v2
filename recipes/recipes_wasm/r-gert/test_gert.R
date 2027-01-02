print('Loading gert package')
library(gert)
print('... gert package loaded successfully')

test_1 <- function() {
    cfg <- libgit2_config()
    print(cfg)
    stopifnot(is.list(cfg) || is.data.frame(cfg) || length(cfg) > 0)
}

test_2 <- function() {
    tmp <- tempfile("gert-repo-")
    dir.create(tmp)
    git_init(path = tmp)
    stopifnot(dir.exists(file.path(tmp, ".git")) || file.exists(file.path(tmp, ".git")))
    info <- git_info(repo = tmp)
    print(info)
}

test_3 <- function() {
    repo <- git_init(tempfile("gert-merge-"))
    git_config_set("user.name", "Ada", repo = repo)
    git_config_set("user.email", "ada@example.com", repo = repo)
    commit <- function(file, text) {
        writeLines(text, file.path(repo, file))
        git_add(file, repo = repo)
        git_commit(paste("Change", file), repo = repo)
    }
    first <- commit("a.txt", "one")
    stopifnot(grepl("^[0-9a-f]{40}$", first))
    main <- git_branch(repo = repo)

    git_branch_create("feature", repo = repo)
    commit("b.txt", "two")
    git_branch_checkout(main, repo = repo)
    stopifnot(!file.exists(file.path(repo, "b.txt")))
    commit("a.txt", "three")
    stopifnot(identical(git_merge_find_base("feature", repo = repo), first))
    stopifnot(git_merge_analysis("feature", repo = repo) == "normal")
    git_merge("feature", repo = repo)
    log <- git_log(repo = repo)
    print(log)
    # git_log follows the first parent only: the merge and the two commits on main
    stopifnot(nrow(log) == 3, identical(log$merge, c(TRUE, FALSE, FALSE)), file.exists(file.path(repo, "b.txt")))

    writeLines("four", file.path(repo, "a.txt"))
    stopifnot(git_status(repo = repo)$status == "modified")
    git_stash_save(repo = repo)
    stopifnot(nrow(git_status(repo = repo)) == 0)
    git_stash_pop(repo = repo)
    stopifnot(readLines(file.path(repo, "a.txt")) == "four")
}

print("Running test_1")
test_1()

print("Running test_2")
test_2()

print("Running test_3")
test_3()
