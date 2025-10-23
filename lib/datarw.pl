# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: datarw.pl
#	Description:
#		ゲームデータ読み込み・書き込みのためのライブラリ
#	Dependency: filerw.pl
#               gameprg.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/26		1.00.0000		新規作成
#
# ---------------------------------------------------------


# --- --- --- サブルーチン

# --- ListLords
# --- 戦力値でソートされた大名データ配列を取得する
#
# 引数: なし
# 返値: ソート済みの大名データ配列

sub ListLords
{
	# 全大名データの取得
	my @lords = &QueryRecord('dat/chr.cgi', '2', '6');

	# ソートテーブル作成
	my @buf = ();
	my @sorted = ();
	my %sorttbl = ();
	my $idx = 0;
	foreach $lord (@lords){
		# データ配列化
		@buf = split("\t", $lord);
		# 戦力値を取得
		$sorttbl{$idx} = &CalcPower($buf[0]);
		$idx++;
	}

	# ソート実行
	foreach $key (sort {$sorttbl{$b} <=> $sorttbl{$a}} keys %sorttbl){
		push @sorted, $lords[$key];
	}

	return @sorted;
}


# --- ListCharacters
# --- 指定された大名配下の、実力値でソートされた
#     武将データ配列を取得する
#
# 引数: 大名ID
# 返値: ソート済みの武将データ配列

sub ListCharacters
{
	# 引数の取得
	my $lid = $_[0];

	# 全所属武将レコードの取得
	my @chrs = &QueryRecord('dat/chr.cgi', '7', $lid);

	# ソートテーブル配列の作成
	my @buf = ();
	my %sorttbl = ();
	my $idx = 0;
	foreach $chr (@chrs){
		# 配列化
		@buf = split("\t", $chr);
		# 大名自身は除外
		if( $buf[2] == 6 ){
			$idx++;
			next;
		}
		$sorttbl{$idx} = $buf[3];
		$idx++;
	}

	# 返値配列の作成
	my @ret = ();
	foreach $key (sort {$sorttbl{$b} <=> $sorttbl{$a}} keys %sorttbl){
		push @ret, $chrs[$key];
	}

	return @ret;
}


# --- ListLands
# --- 大名の領国リストから領国名文字列を作成する
#
# 引数: 大名ID
# 返値: 領国名文字列

sub ListLands
{
	# 引数の取得
	my $idx = $_[0];
	# 返値の初期化
	my $ret = '';

	# 配列化
	my @lands = split(",", $idx);

	if( $#lands < 0 ){
		# 領国なしの場合
		return 'なし';
	}
	# 領国ループ
	my @buf = ();
	foreach $land (@lands){
		@buf = &ReadRecord('dat/area.cgi', '0', $land);
		$ret .= "$buf[1]、";
	}
	$ret =~ s/、$//;

	return $ret;
}

1;

