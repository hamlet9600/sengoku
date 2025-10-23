# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: userreg.pl
#	Description:
#		ユーザ登録関係の入出力のためのライブラリ
#	Dependency: filerw.pl
#               logrw.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/24		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- サブルーチン

# --- CheckDupli
# --- ユーザ登録データの重複チェックをする
#
# 引数: ユーザデータの配列リファレンス（ユーザ名、武将姓名）,
#       ユーザ名チェックフラグ
# 返値: 0=OK, 1以上=NG（データのインデックス+1）

sub CheckDupli
{
	# 引数の取得
	my ($ref, $flg) = @_;
	my @dat = @$ref;
	my @chk1 = ();
	my @chk2 = ();
	my $file1 = 'dat/users.cgi';
	my $file2 = 'dat/chr.cgi';

	@chk1 = &ReadRecord($file1, 1, $dat[0]);		# ユーザ名
	if($flg == 1){
		if( $chk1[0] ne '' ){ return 1; }
	}
	my @flt = ('', '', '', '', $dat[1], $dat[2], '',
		'', '', '', '', '', '', '', '');
	@chk2 = &FilterRecord($file2, \@flt);		# 武将名
	my @buf = ();
	if( $#chk2 >= 0 ){
		foreach $line (@chk2){
			@buf = split("\t", $line);
			if($chk1[3] ne $buf[0]){
				# 武将IDが一致しない＝他人の武将のとき
				return 2;
			}
		}
	}

	return 0;
}


# --- AddUser
# --- ユーザ登録データを追加する
#
# 引数: ユーザデータの配列リファレンス
# 返値: なし

sub AddUser
{
	# 引数の取得
	my $ref = $_[0];
	my @dat = @$ref;

	# ID最大値の取得
	my @maxu = &FindMax('dat/users.cgi');
	my @maxc = &FindMax('dat/chr.cgi');
	my ($uid, $cid) = (0, 0);
	if($#maxu < 0){ $uid = 1; } else { $uid = $maxu[0] + 1; }
	if($#maxc < 0){ $cid = 1; } else { $cid = $maxc[0] + 1; }
	my $tm = time();

	my $lineu = "$uid\t$dat[0]\t$dat[1]\t$cid\t$tm\n";
	my $linec = "$cid\t$uid\t1\t0\t$dat[2]\t$dat[3]\t$dat[4]\t$dat[5]\t0\t0\t0\t\t0\t0\t0\n";

	&AddRecord('dat/users.cgi', $lineu);
	&AddRecord('dat/chr.cgi', $linec);
}


# --- DelUser
# --- ユーザ登録データを削除する
#
# 引数: 削除対象のユーザID
# 返値: なし

sub DelUser
{
	# 引数の取得
	my $user = $_[0];

	# 武将データの取得
	my @chr = &ReadRecord('dat/chr.cgi', '1', $user);

	# レコードの削除
	&DelRecord('dat/users.cgi', '0', $user);
	&DelRecord('dat/chr.cgi', '1', $user);

	# システムメッセージ出力
	my $msg = "<p><em>$chr[4]$chr[5]<\/em>は行方不明になりました。<\/p>";
	my @sysmsg = ('','0','1','',time(),'','','','',$msg);
	&WriteLog(\@sysmsg);

	if($chr[2] eq '6'){			# 大名の場合
		# 配下武将のリストを取得
		my @stf = &QueryRecord('dat/chr.cgi', '7', $chr[0]);
		foreach $st (@stf){
			chomp $st;
			@prm = split("\t",$st);
			# 新しい所属IDを作成
			$nwldid = int(rand(7)) + 1;
			# 所属IDの書き換え
			&RenewRecord('dat/chr.cgi', '0', $prm[0], '7', $nwldid);
		}
	}
}


# --- EncryptPass
# --- パスワードを暗号化する
#
# 引数: パスワード文字列
# 返値: 暗号化済み文字列

sub EncryptPass
{
	# 引数の取得
	my $pass = $_[0];

	my @chrs = ('a'..'z', 'A'..'Z', '0'..'9');

	my $salt = $chrs[int(rand($#chrs - 1))];
	$salt .= $chrs[int(rand($#chrs - 1))];
	$ret = crypt $pass, $salt;

	return $ret;
}


# --- CheckPass
# --- IDとパスワードを照合する
#
# 引数: ユーザID,
#       パスワード
# 返値: 0=OK, 1=IDなし, 2=不一致

sub CheckPass
{
	# 引数の取得
	my($uid, $pass) = @_;
	my $check = 0;

	my @dat = &ReadRecord('dat/users.cgi', '1', $uid);
	if( $dat[0] eq '' ){
		$check = 1;
	}elsif( crypt($pass, $dat[2]) ne $dat[2] ){
		$check = 2;
	}else{
		$check = 0;
	}

	return $check;
}


1;

