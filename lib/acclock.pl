# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: acclock.pl
#	Description:
#		アクセス制限のためのライブラリ
#	Dependency: filerw.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2004/04/01		1.31.0000		新規作成
#
# ---------------------------------------------------------


# --- --- --- サブルーチン

# --- AccLockCheck
# --- ユーザのIPをチェックして処理する
#
# 引数: なし
# 返値: なし

sub AccLockCheck
{
	my @susp = &ReadFile('dat/lock.cgi');

	foreach $ips (@susp){
		chomp $ips;
		if($ENV{'REMOTE_ADDR'} =~ /^$ips\./){
			if($S_locktype == 0){
				print "Status: 404\n\n";
			}else{
				print 'Location: ' . $S_redirurl;
				print "\n\n";
			}
			exit(0);
		}
	}
}

1;

