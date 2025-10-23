# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: logrw.pl
#	Description:
#		ログの読み込み・書き込みのためのライブラリ
#	Dependency: filerw.pl
#	            setting.pl
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/25		1.00.0000		新規作成
#	2002/06/10		1.00.1000		二重投稿判定のバグ修正
#									ログ上限数判定のバグ修正
#	2002/09/08		1.00.3000		投稿内容に無関係にメールアドレス
#									エラーが出てしまうバグの修正(?)
#	2002/09/26		1.10.0000		ログ上限数判定にシステムメッセージを
#									含めるよう修正し、上限超過ぶんを一度に
#									削除するよう修正
#	2002/09/27		1.10.1000		上限超過ログ削除処理のバグ修正
#	2002/11/06		1.11.1000		返信タイトルが化けるバグ修正のため
#									関数RevContentを追加
#	2003/02/25		1.30.0000		投稿ソート方法の設定による処理を追加
#
# ---------------------------------------------------------


# --- --- --- サブルーチン

# --- EditContent
# --- 内容をログの形式に変換する
#
# 引数: 投稿の内容
# 返値: 編集済みの内容

sub EditContent
{
	# 引数の取得
	my $cont = $_[0];

	# HTMLタグの除去
	$cont =~ s/&/&amp;/g;
	$cont =~ s/ /&nbsp;/g;
	$cont =~ s/\t/　　/g;
	$cont =~ s/</&lt;/g;
	$cont =~ s/>/&gt;/g;
	$cont =~ s/\r\n/<br>/g;
	$cont =~ s/(\r|\n)/<br>/g;

	return $cont;
}


# --- RevContent
# --- ログの形式から表示用の内容に変換する
#
# 引数: ログの文字列
# 返値: 変換後の文字列

sub RevContent
{
	# 引数の取得
	my $cont = $_[0];

	# 変換
	$cont =~ s/&lt;/</g;
	$cont =~ s/&gt;/>/g;
	$cont =~ s/&nbsp;/ /g;
	$cont =~ s/&amp;/&/g;

	return $cont;
}


# --- WriteLog
# --- ログを書き込む
#
# 引数: ログデータ配列へのリファレンス
# 返値: なし

sub WriteLog
{
	# 引数の取得
	my $ref = $_[0];
	my @dat = @$ref;
	my @line = @dat;
	my $file = 'dat/log.cgi';
	my @temp = ();
	my($minid, $mintm, $i) = ();
	my @qr = ();
	my @qm = ();

	if( $dat[0] ne '' ){		# 返信のとき
		@temp = &QueryMax($file, '0', $dat[0], '1');
		# サブIDに加算
		$line[1] = $temp[1] + 1;
	}else{
		@temp = &FindMax($file, '0');
		# レスIDに加算
		$line[0] = $temp[0] + 1;
	}

	my $out = join("\t", @line);
	$out .= "\n";

	# データ追加
	&AddRecord($file, $out);

	# レスの取得と数のチェック（サブID=0、SMフラグ=0）
	my @filt = ('','0','','','','','','','','');
	my @res = &FilterRecord($file, \@filt);
	my $tcnt = $#res;

	if( $tcnt >= $S_maxres ){		# 制限をオーバー
		for($i=0; $i < $tcnt - $S_maxres + 1; $i++){
			# オーバー個数分ループ
			$minid = 0;
			$mintm = time() + (24 * 3600);
			# レコード再取得
			@res = &FilterRecord($file, \@filt);
			foreach $r (@res){
				@qr = split("\t", $r);
				# 同じIDのうち投稿日時が最大のレコードを取得
				@qm = &QueryMax($file, '0', $qr[0], '4');
				if( $qm[4] < $mintm ){		# 最小値以下なら更新
					$minid = $qm[0];
					$mintm = $qm[4];
				}
			}
			# 最も最新投稿日時の古いレス群を削除
			&DropRecord($file, '0', $minid);
		}
	}
}


# --- ReadLog
# --- 指定した範囲のログを取得する
#
# 引数: ページ番号
# 返値: ソート済み親ログデータ配列

sub ReadLog
{
	# 引数の取得
	my $page = $_[0];
	# 空文字列の場合、1ページ
	if($page eq ''){ $page = 1; }

	# 全親レス取得
	my @all = &QueryRecord('dat/log.cgi', '1', '0');

	# ソートテーブル作成
	my @dat = ();
	my @buf = ();
	my %sorttbl = ();
	my $idx = 0;
	my @sorted = ();
	if($S_sorttype == 0){
		# ソート方法が2ちゃんねる式のとき
		foreach $res (@all){
			@dat = split("\t",$res);
			# 投稿日時が最新の子レスを取得
			@buf = &QueryMax('dat/log.cgi','0', $dat[0], '4');
			# 親配列番号→最新投稿日時のハッシュ作成
			$sorttbl{$idx} = $buf[4];
			$idx++;
		}

		# 全親レス配列のソート
		foreach $key ( sort {$sorttbl{$b} <=> $sorttbl{$a}} keys %sorttbl ){
			push @sorted, $all[$key];
		}
	}else{
		@sorted = reverse(@all);
	}

	# 取得親レス範囲の計算
	my $from = ($page - 1) * $S_resperpage;
	# 範囲親レスの取得
	my @ret = splice(@sorted, $from, $S_resperpage);

	return @ret;
}


# --- CheckIllegal
# --- 二重投稿・連続投稿をチェックする
#
# 引数: フォームデータハッシュへのリファレンス
# 返値: 違反なし=0, 二重投稿=1, 連続投稿=2, 両方=3

sub CheckIllegal
{
	# 引数の取得
	my $ref = $_[0];
	my %form = %$ref;

	# 返値の初期化
	my $ret = 0;

	if($S_dblcheck == 1){
		# 二重投稿チェックありの場合
		my @filt = ('','','',$form{'un'},'','','','','', &EditContent($form{'cont'}));
		my @chk = &FilterRecord('dat/log.cgi', \@filt);
		if( $#chk > 0 ){ $ret += 1; }
	}
	# 連続投稿チェック
	# 同ユーザの最新レスを取得
	my @renc = &QueryMax('dat/log.cgi', '3', $form{'un'}, '4');
	if( $#renc > 0 ){
		# 該当あり
		my $last = $renc[4];
		if((time() - $last) < ($S_postlock * 60)){
			# 設定制限時間内
			$ret += 2;
		}
	}

	return $ret;
}


# --- CheckPostData
# --- 投稿内容をチェックする
#
# 引数: フォームデータハッシュへのリファレンス
# 返値: 違反なし=0, メールアドレス不正=1, URL不正=2,
#       投稿文字数オーバー=3

sub CheckPostData
{
	# 引数の取得
	my $ref = $_[0];
	my %form = %$ref;

	# メールアドレスチェック
	if( $form{'em'} ne '' ){
		unless( $form{'em'} =~ /[\w\-]+@[\w\-]{3,}.[\w\-]{2,}/ ){  return 1; }
	}
	# URLチェック
	if( $form{'hp'} ne '' ){
		unless( $form{'hp'} =~ /^http\:\/\/[\w\-]+/ ){ return 2; }
	}
	# 投稿文字数チェック
	unless($S_byteperres == 0){
		if( length($form{'cont'}) > $S_byteperres ){ return 3; }
	}

	return 0;
}

1;

