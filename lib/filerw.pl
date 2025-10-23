# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Library name: filerw.pl
#	Description:
#		テキストファイル入出力のためのライブラリ
#	Dependency: NONE
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/16		1.00.0000		新規作成
#
# ---------------------------------------------------------

# --- --- --- サブルーチン

# --- ReadFile
# --- データファイルの内容をすべて取得する
#
# 引数: ファイル名
# 返値: データ行の配列

sub ReadFile
{
	# 引数の取得
	my $file = $_[0];

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	my @ret = <DATAFILE>;
	close DATAFILE;

	return @ret;
}


# --- ReadRecord
# --- データファイルから、指定した位置に
#     指定したデータを含む行を取得する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ
# 返値: 該当行のデータ配列

sub ReadRecord
{
	# 引数の取得
	my($file, $indx, $cont) = @_;
	my @ret = ();

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	while(<DATAFILE>){
		chomp;
		my @temp = split "\t";
		if( $temp[$indx] eq $cont ){
			@ret = @temp;
			last;
		}
	}
	close DATAFILE;

	return @ret;
}


# --- QueryRecord
# --- データファイルから、指定した位置に
#     指定したデータを含む複数の行をすべて取得する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ
# 返値: 該当行の配列

sub QueryRecord
{
	# 引数の取得
	my($file, $indx, $cont) = @_;
	my @ret = ();

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	while(<DATAFILE>){
		chomp;
		my @temp = split "\t";
		if( $temp[$indx] eq $cont ){
			push @ret, $_;
		}
	}
	close DATAFILE;

	return @ret;
}


# --- FilterRecord
# --- データファイルから、配列要素がすべて一致する
#     データを含む複数の行をすべて取得する
#
# 引数: ファイル名,
#       検索データの配列のリファレンス
#       （条件なしは空白）
# 返値: 該当行の配列

sub FilterRecord
{
	# 引数の取得
	my($file, $ref) = @_;
	my @filt = @$ref;
	my @ret = ();

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	while(<DATAFILE>){
		chomp;
		my @temp = split "\t";
		my $cnt = 0;
		my $chk = 1;
		foreach $f (@filt){
			if(( $filt[$cnt] ne '' ) &&
				( $temp[$cnt] ne $filt[$cnt] )){
				$chk *= 0;
			}
			$cnt++;
		}
		if( $chk == 1 ){ push @ret, $_; }
	}
	close DATAFILE;

	return @ret;
}


# --- WriteFile
# --- データファイルのすべての内容を書き込む
#
# 引数: ファイル名,
#       データ行の配列のリファレンス
# 返値: なし

sub WriteFile
{
	# 引数の取得
	my($file, $dataref) = @_;

	# ファイルのオープン、ライト
	open DATAFILE, ">$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	print DATAFILE @$dataref;
	close DATAFILE;
}


# --- AddRecord
# --- データファイルにデータ行を追加する
#
# 引数: ファイル名,
#       データ行のデータ
# 返値: なし

sub AddRecord
{
	# 引数の取得
	my($file, $line) = @_;

	# ファイルのオープン、ライト
	open DATAFILE, ">>$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	print DATAFILE $line;
	close DATAFILE;
}


# --- RenewRecord
# --- データファイルの、指定した位置に
#     指定したデータを含む複数の行をすべて更新する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ,
#       更新位置,
#       更新データのリファレンス
#       （配列:全行, スカラー:更新位置のみ）
# 返値: なし

sub RenewRecord
{
	# 引数の取得
	my($file, $sidx, $scnt, $widx, $dataref) = @_;

	# ファイルリード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	my @data = <DATAFILE>;
	close DATAFILE;

	open DATAFILE, ">$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };

	# 該当行検索、データ置換
	for($i = 0; $i < ($#data + 1); $i++ ){
		my @sdata = split("\t", $data[$i]);
		chomp $sdata[$sidx];
		if($sdata[$sidx] eq $scnt){
			if(ref($dataref) eq 'ARRAY'){
				# 配列のとき
				$data[$i] = join "\t", @$dataref;
			}elsif(ref($dataref) eq 'SCALAR'){
				# スカラーのとき
				$sdata[$widx] = $$dataref;
				$data[$i] = join "\t", @sdata;
			}
		}
		chomp $data[$i];
		$data[$i] .= "\n";
	}

	# ファイルライト
	print DATAFILE @data;
	close DATAFILE;
}


# --- DelRecord
# --- データファイルから、指定した位置に
#     指定したデータを含む行を削除する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ
# 返値: なし

sub DelRecord
{
	# 引数の取得
	my($file, $indx, $cont) = @_;

	# ファイルリード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	my @data = <DATAFILE>;
	close DATAFILE;

	open DATAFILE, ">$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };

	# 該当行検索、削除
	for($i = 0; $i < ($#data + 1); $i++ ){
		my @sdata = split("\t", $data[$i]);
		chomp $sdata[$indx];
		if($sdata[$indx] eq $cont){
			splice @data, $i, 1;
			last;
		}
	}

	# ファイルライト
	print DATAFILE @data;
	close DATAFILE;
}


# --- DropRecord
# --- データファイルから、指定した位置に
#     指定したデータを含む複数の行をすべて削除する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ
# 返値: なし

sub DropRecord
{
	# 引数の取得
	my($file, $indx, $cont) = @_;
	my @wdat = ();

	# ファイルリード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	my @data = <DATAFILE>;
	close DATAFILE;

	open DATAFILE, ">$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };

	# 該当行検索、削除
	for($i = 0; $i < ($#data + 1); $i++ ){
		my @sdata = split("\t", $data[$i]);
		chomp $sdata[$indx];
		if($sdata[$indx] ne $cont){
			push @wdat, $data[$i];
		}
	}

	# ファイルライト
	print DATAFILE @wdat;
	close DATAFILE;
}


# --- FilterDelete
# --- データファイルから、配列要素がすべて一致する
#     データを含む複数の行をすべて削除する
#
# 引数: ファイル名,
#       フィルタ配列へのリファレンス
# 返値: なし

sub FilterDelete
{
	# 引数の取得
	my($file, $ref) = @_;
	my @filt = @$ref;

	# ファイルリード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	my @data = <DATAFILE>;
	close DATAFILE;

	open DATAFILE, ">$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };

	# 該当行検索、削除
	my @sdata = ();
	my $cnt = 0;
	my $chk = 0;
	my $i = 0;
	for($i = 0; $i < ($#data + 1); $i++ ){
		@sdata = split("\t", $data[$i]);
		$cnt = 0;
		$chk = 1;
		foreach $f (@filt){
			chomp $sdata[$cnt];
			if(( $filt[$cnt] ne '' ) &&
				( $sdata[$cnt] ne $filt[$cnt] )){
				$chk *= 0;
			}
			$cnt++;
		}
		if( $chk == 1 ){
			splice @data, $i, 1;
		}
	}

	# ファイルライト
	print DATAFILE @data;
	close DATAFILE;
}


# --- FindMax
# --- データファイルから、指定した位置の
#     項目が最大値である行を取得する
#
# 引数: ファイル名,
#       データ位置
# 返値: 該当行のデータ配列

sub FindMax
{
	# 引数の取得
	my($file, $indx) = @_;
	my @ret = ();
	my $crmax = 0;

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	while(<DATAFILE>){
		chomp;
		my @temp = split("\t", $_);
		if( $temp[$indx] > $crmax ){
			@ret = @temp;
			$crmax = $temp[$indx];
		}
	}
	close DATAFILE;

	return @ret;
}


# --- QueryMax
# --- データファイルから、指定した位置に
#     指定したデータを含む行のうち、指定した
#     項目が最大値である行を取得する
#
# 引数: ファイル名,
#       データ位置,
#       検索データ,
#       最大値検索位置
# 返値: 該当行のデータ配列

sub QueryMax
{
	# 引数の取得
	my($file, $qindx, $dat, $mxidx) = @_;
	my @ret = ();
	my $crmax = 0;

	# ファイルのオープン、リード
	open DATAFILE, "<$file" or die "File Open Error:$!";
	eval{ flock DATAFILE, 2; };
	while(<DATAFILE>){
		chomp;
		my @temp = split "\t";
		if(( $temp[$qindx] eq $dat ) &&
			( $temp[$mxidx] > $crmax )){
			@ret = @temp;
			$crmax = $temp[$mxidx];
		}
	}
	close DATAFILE;

	return @ret;
}

1;

